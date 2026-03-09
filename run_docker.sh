# Build the Docker image
# Use this command to build the Docker image:
docker build -t banhuman .

# Run the Docker container (map port 8000 to host)
docker run -d --name banhuman-container -p 8000:8000 banhuman

# Alternative: Run with interactive mode for debugging
# docker run -it --rm -p 8000:8000 banhuman

# To view container logs:
# docker logs -f banhuman-container

# To stop the container:
# docker stop banhuman-container

# To remove container after stopping:
# docker rm banhuman-container