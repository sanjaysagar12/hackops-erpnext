import json
import os
from datetime import datetime, timezone

import re
import requests
from dotenv import load_dotenv

from email_reader import fetch_vendor_replies


def _get_site_name(bench_path: str) -> str:
	path = os.path.join(bench_path, "frappe-bench", "sites", "currentsite.txt")
	if not os.path.exists(path):
		return "mysite.local"

	with open(path, "r", encoding="utf-8") as handle:
		value = handle.read().strip()
	return value or "mysite.local"


def _load_env() -> None:
	repo_root = os.path.abspath(os.path.dirname(__file__))
	bench_env = os.path.join(repo_root, "frappe-bench", ".env")
	load_dotenv(bench_env)
	load_dotenv()


def _get_env_value(key: str) -> str:
	_load_env()
	value = os.getenv(key)
	if not value:
		raise RuntimeError(f"Missing {key} in .env")
	return value


def _get_log_path(bench_path: str, site_name: str) -> str:
	return os.path.join(
		bench_path,
		"frappe-bench",
		"sites",
		site_name,
		"private",
		"logs",
		"procurement_email_logs.json",
	)


def _load_logs(log_path: str) -> list[dict]:
	if not os.path.exists(log_path):
		return []

	with open(log_path, "r", encoding="utf-8") as handle:
		data = json.load(handle)
	return data if isinstance(data, list) else []


def _write_logs(log_path: str, logs: list[dict]) -> None:
	os.makedirs(os.path.dirname(log_path), exist_ok=True)
	with open(log_path, "w", encoding="utf-8") as handle:
		json.dump(logs, handle, indent=2)


def _normalize_reply(reply, fallback_supplier: str, fallback_email: str) -> dict:
	if isinstance(reply, dict):
		return {
			"supplier": reply.get("supplier") or fallback_supplier,
			"email": reply.get("email") or fallback_email,
			"rfq_id": reply.get("rfq_id") or "",
			"body": reply.get("body") or reply.get("text") or "",
			"attachments": reply.get("attachments") or [],
		}
	return {
		"supplier": fallback_supplier,
		"email": fallback_email,
		"rfq_id": "",
		"body": str(reply or ""),
		"attachments": [],
	}


def _score_reply_with_huggingface(text: str, items: list, attachments: list) -> dict:
	print("..... (Hugging Face scoring)")
	api_key = _get_env_value("HF_API_KEY")
	url = "https://router.huggingface.co/v1/chat/completions"

	items_text = json.dumps(items or [], ensure_ascii=False)
	text_block = text or ""

	prompt = (
		"You are scoring a vendor quotation response.\n"
		"Return JSON ONLY with keys: score, breakdown, extracted.\n"
		"score: number 0-100.\n"
		"breakdown: object with numeric sub-scores.\n"
		"extracted: object with fields price_per_unit, total_cost, delivery_days, payment_terms, warranty, quality, compliance, risk.\n"
		"Use the response text and any attached PDF content.\n"
		f"Items JSON: {items_text}\n"
		f"Response Text: {text_block}\n"
	)

	# Attachments are not directly supported in text, so mention their presence
	if attachments:
		prompt += f"\nPDF Attachments: {', '.join([a.get('filename','') for a in attachments])} (content available as base64 if needed)"

	payload = {
		"model": "meta-llama/Meta-Llama-3-70B-Instruct",
		"messages": [
			{"role": "user", "content": prompt}
		],
		"max_tokens": 512,
		"temperature": 0.2
	}

	headers = {
		"Authorization": f"Bearer {api_key}",
		"Content-Type": "application/json"
	}

	try:
		response = requests.post(url, json=payload, headers=headers, timeout=60)
		response.raise_for_status()
		data = response.json()
		text_out = (
			data.get("choices", [{}])[0]
			.get("message", {})
			.get("content", "")
		)
		if not text_out:
			print("\n--- HF AI RAW JSON ---\n", data, "\n----------------------\n")

		print("\n--- HF AI RAW RESPONSE ---\n", text_out, "\n----------------------\n")

		parsed = {}
		if text_out:
			try:
				parsed = json.loads(text_out)
			except Exception:
				match = re.search(r"\{[\s\S]*\}", text_out)
				if match:
					try:
						parsed = json.loads(match.group(0))
					except Exception:
						parsed = {}

		return parsed if isinstance(parsed, dict) else {"error": "AI response not a dict", "raw": text_out}
	except Exception as exc:
		print("HF AI scoring error:", exc)
		return {"error": str(exc)}


def _update_logs_with_replies(logs: list[dict], replies: list) -> list[dict]:
	updated = []
	reply_by_email = {}
	reply_by_id = {}
	for reply_raw in replies:
		reply = _normalize_reply(reply_raw, "", "")
		email_key = (reply.get("email") or "").lower()
		rfq_id = reply.get("rfq_id") or ""
		if email_key:
			reply_by_email[email_key] = reply
		if rfq_id:
			reply_by_id[rfq_id] = reply

	for log in logs:
		rfq_id = log.get("rfq_id") or ""
		email_key = (log.get("email") or "").lower()
		reply = reply_by_id.get(rfq_id) if rfq_id else reply_by_email.get(email_key)
		if reply and (reply.get("body") or reply.get("attachments")):
			items = log.get("items") or []
			result = _score_reply_with_huggingface(reply.get("body", ""), items, reply.get("attachments") or [])
			log["response"] = reply.get("body")
			log["score"] = result.get("score") if isinstance(result.get("score"), (int, float)) else 0
			log["score_breakdown"] = result.get("breakdown") or {}
			log["llm_extracted"] = result.get("extracted") or {}
			log["llm_error"] = result.get("error", "")
			log["response_updated_at"] = datetime.now(timezone.utc).isoformat()
		updated.append(log)
	return updated


def _apply_batch_suggestion(logs: list[dict]) -> list[dict]:
	scored = [log for log in logs if isinstance(log.get("score"), (int, float))]
	ranked = sorted(scored, key=lambda x: x.get("score", 0), reverse=True)
	for idx, log in enumerate(ranked, start=1):
		log["batch_suggested"] = idx
	return logs


def _sort_by_score(logs: list[dict]) -> list[dict]:
	def _score_value(entry: dict) -> float:
		value = entry.get("score")
		return float(value) if isinstance(value, (int, float)) else -1.0

	return sorted(logs, key=_score_value, reverse=True)


def main() -> None:
	bench_path = os.path.abspath(os.path.dirname(__file__))
	site_name = _get_site_name(bench_path)
	log_path = _get_log_path(bench_path, site_name)

	logs = _load_logs(log_path)
	if not logs:
		print("No logs found. Skipping.")
		return

	replies = fetch_vendor_replies()
	if not replies:
		print("No vendor replies found. Skipping.")
		return

	logs = _update_logs_with_replies(logs, replies)
	logs = _apply_batch_suggestion(logs)
	logs = _sort_by_score(logs)
	_write_logs(log_path, logs)

	print("Updated logs with vendor replies and scores.")


if __name__ == "__main__":
	main()
