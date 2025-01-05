set -e

IMAGE_NAME="aethra-api"
CONTAINER_NAME="aethra-api-container"
PORT=8002

echo "Building the Docker image..."
docker build -t $IMAGE_NAME .

echo "Stopping any existing container with the same name..."
docker stop $CONTAINER_NAME || true
docker rm $CONTAINER_NAME || true

echo "Running the Docker container..."
docker run -d -p $PORT:8002 --name $CONTAINER_NAME $IMAGE_NAME

echo "Container deployed successfully!"
echo "Visit http://localhost:$PORT to access the application."
