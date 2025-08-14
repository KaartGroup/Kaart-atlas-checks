# Use base image: https://github.com/keeganwitt/docker-gradle
FROM gradle:jdk11

# Install Python and pip
RUN apt-get update && apt-get install -y python3 python3-pip osmium gdal-bin

# Install the requests module
RUN pip3 install requests


WORKDIR /app

# Copy the project files into the Docker container
COPY . .


# Run the command
CMD ["python3", "atlas_checks_workflow.py"]


