# Use the official Nginx image
FROM nginx:alpine

# Copy the Nginx configuration file into the container
COPY nginx.conf /etc/nginx/conf.d/default.conf
