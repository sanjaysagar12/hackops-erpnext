#!/bin/bash
cd /mnt/c/Workspace/hackathon/origin/erpnext

# Remove the conflicting mariadb container (frappe-mariadb)
docker rm -f frappe-mariadb

# Restart our docker-compose so it gets port 3306 properly
docker compose down
docker compose up -d

# Wait for mariadb to actually start accepting connections
echo "Waiting for MariaDB to start..."
sleep 15

# Go to bench directory
cd frappe-bench

# Set the correct db permissions to root inside the new container just in case
docker exec erpnext-mariadb-1 mysql -u root -proot -e "GRANT ALL PRIVILEGES ON *.* TO 'root'@'%' IDENTIFIED BY 'root' WITH GRANT OPTION; FLUSH PRIVILEGES;"

# Now create site
echo "Creating new site..."
bench new-site mysite.local --no-mariadb-socket --admin-password admin --db-root-password root

# Get and install ERPNext APP
echo "Getting ERPNext version 15..."
bench get-app erpnext --branch version-15

echo "Installing ERPNext to mysite.local..."
bench --site mysite.local install-app erpnext
