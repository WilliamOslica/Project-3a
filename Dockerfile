#Use an official python image as the base image
FROM python:3.8-slim-buster

#set the working directory in a container to /app
WORKDIR /app

#Copy the contents of the current directory into the container /app directory
COPY . /app

#Upgrade pip
RUN pip install --upgrade pip

#Install any needed packages
RUN pip install --no-cache-dir -r requirements.txt

#set the default command to run when starting the container
CMD ["python", "app.py"]