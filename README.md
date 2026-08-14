# Requirments

1. Set up a small Kubernetes environment on your laptop or desktop.

2. Create a simple web application which runs in a Kubernetes pod, and a Kubernetes cron job, as follows:
generated a flask app with simple copilot prompts for the webapp and cronjob 

3. The cron job should run several times a day. (You can choose the exact schedule.) It should gather useful information about the system it’s running on, and store that information in some backend data store accessible to the web app.


4. The web app should display the useful information the cron job gathers, plus the cron job’s last run time.

5. Do whatever is required in Kubernetes to make the web app accessible by someone using a normal web browser (not running inside Kubernetes or any containerization) on your laptop or desktop.

6. Do whatever is required in Kubernetes to ensure that if the web app becomes heavily loaded by user requests, it will be able to scale up to handle more requests. (You do not have to create that load in your demo webapp, but show us how you would provide such scalability.)

7. Any other embellishments you wish to add to make the app more robust, secure, or user-friendly are optional, but feel free to do so if it will demonstrate your skills and thought processes.

## Creating K8s

This is the step that I am the least familiar with as I don't create kubernetes clusters often but I do manage them.

for this example I used minikube, which, once installed, will build a virtualized kubernetes cluster with a single node with `minikube start` it will house the whole cluster in a group of docker containers 


## Create Namespace to house apps in

kubectl will automatically connect to the running cluster, but the context can be configured / fixed if it doesn't
```
kubectl create namespace exampleapp
```

## Starting with cron job

creating system monitor shell script since simpler is better and we want system info which is trivial when done in a shell script, the entire script is as follows

```
#!/bin/bash

echo "System Information" > file.txt
echo "------------------" >> file.txt
hostnamectl >> file.txt
echo "------------------" >> file.txt

echo "Kubernetes Information" >> file.txt
echo "------------------" >> file.txt
kubectl describe nodes >> file.txt
echo "------------------" >> file.txt
```

create a docker file for this, I asked copilot to do this with "create a dockerfile that will containerize the system-monitor.sh script in the same folder" 

the output was 
```
FROM ubuntu:22.04

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates curl bash \
    && curl -fsSL https://dl.k8s.io/release/v1.30.0/bin/linux/amd64/kubectl -o /usr/local/bin/kubectl \
    && chmod +x /usr/local/bin/kubectl \
    && rm -rf /var/lib/apt/lists/*

COPY system-monitor.sh /app/system-monitor.sh
RUN chmod +x /app/system-monitor.sh

ENTRYPOINT ["/app/system-monitor.sh"]
```

using ubuntu as our base image keepts things simple because it has most things we could ever want, and it includes hostnamectl which is provided by systemd, but not every linux distro includes systemd

we can run build the image with `docker build -t swtaylor/cronjob-monitor cronjob\` since I am already logged into docker on my cli I can then `docker push swtaylor/cronjob-monitor` so minikube can pick it up

I ended up tweaking this a bit to adhear to what is available in the in the ubuntu container that was used. This could be optimized depending on use case to reduce memory and cpu usage.

## The web app

This was mostly a one shot prompt of "create a python api that will respond with the contents of the /data/output/file.txt file" it did a pretty good job with one exception, it returned the file body as json. 
Depending on the usecase that is fine, but I wanted it to look a little nicer so I replaced newline characters with <br> and returned the content as a string instead of json.

The dockerfile here was also a one shot prompt of "write a docker file that will run the main.py file" and provided the file within context, this worked perfectly with one exception. I didn't have my own docker dns settings configured properly, so pip was not able to reach out to the internet, I fixed my `/etc/docker/daemon.json` file including `8.8.8.8` and `1.1.1.1` as dns entries and it installed the pip dependencies properly.

## accessing the webapp externally

setting up a service routing will allow us to view the webapp outside of the cluster and expose a port to the outside network

the webapp is already listening on `8080` we can create a service and expose the NodePort via
`kubectl expose deployment webapp --type=NodePort --port=8080 -n exampleapp`

then show it working
`kubectl get svc`

now it is exposed within the cluster but this is all running in minikube, so we can tell minikube to expose it and give us a url to view it at
`minikube service webapp --url`

## autoscaling

lastly I added an HPA config

```
apiVersion: autoscaling/v1
kind: HorizontalPodAutoscaler
metadata:
  annotations:
  name: web-app
  namespace: exampleapp
spec:
  maxReplicas: 4
  minReplicas: 1
  scaleTargetRef:
    apiVersion: extensions/v1
    kind: Deployment
    name: node-example
  targetCPUUtilizationPercentage: 1
```

this targets the exampleapp namespace and the web-app deployment to scale it if it is getting hit with a lot of traffic.

## Improvements I would make

I have ideas to make the app better in several ways
- better ci/cd
    - versioned images
    - autobuild images
    - decouple the webapp release and the cronjob release
- historical job runs listed in the webapp, this would include a need for a better datastore
    - better datastore, as is if the cluster shuts down improperly the data could be lost
- better "interesting" data provided in the cronjob
- other things I have not thought about