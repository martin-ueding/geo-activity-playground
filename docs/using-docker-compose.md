# Using Docker Compose

With Docker Compose you can download and run GAP in a long-running container, which is prepared with all needed dependencies.  
[Docker](https://www.docker.com/) is a software that allows you to run Linux programs in a container on [Linux](https://docs.docker.com/engine/install/), Mac or Windows  with [Docker Desktop](https://docs.docker.com/desktop/setup/install/windows-install/).  
[Docker Compose](https://docs.docker.com/compose/) is a tool for defining multi-container Docker environments in a single YAML configuration file and deploy it with a single command.

## Create a base directory

You need a [base directory](create-a-base-directory.md), where GAP stores files and activities.  
Import your activities by [Choosing an Activity Source](activity-sources.md).  

## Creating a directory for docker compose stack

The compose project needs a directory, which includes the defining `compose.yaml` file.  
The [base directory](create-a-base-directory.md) can also be in this directory e.g. `/srv/geo-activity-playground/data`.  

```bash
mkdir -p /srv/geo-activity-playground/data
```

`/srv/geo-activity-playground/compose.yaml`

```yaml
services:
  # Defines the geo-activity service
  geo-activity-playground:
    # Specifies the Docker image to be used for this service
    image: ghcr.io/martin-ueding/geo-activity-playground:latest
    # Sets a custom name for the running container
    container_name: geo-activity-playground
    # Maps port 5000 on the host to port 5000 in the container
    # You may change the values to your needs
    # "127.0.0.1:5000:5000" makes GAP only available on localhost
    ports:
      - "5000:5000"
    # Mounts a host directory to a directory within the container
    # You may change the mountpoint to your needs	
    volumes:
      - /srv/geo-activity-playground/data:/data
    # Tunes the HTTP server. The defaults are derived from the available CPU
    # cores and memory; lower them further on a memory-constrained host.
    #environment:
    #  GAP_WORKERS: 1
    #  GAP_THREADS: 2
    # Ensures the container automatically restarts if it stops
    # other options are: no ; unless-stopped ; on-failure
    restart: always
```

The image is published for `linux/amd64` and `linux/arm64`, so it also runs on a 64-bit Raspberry Pi. There is no need to build it yourself.

### Limiting memory usage

Each worker process needs roughly 400 MB of memory. GAP picks the number of workers from the CPU cores and the memory limit of the container, so on a small machine it starts fewer of them automatically. If you want to trim it further, set the [environment variables](starting-the-webserver.md#configuration-via-environment-variables) in the compose file:

```yaml
    environment:
      GAP_WORKERS: 1
      GAP_THREADS: 2
```

## Downloading the image and running the container

```bash
cd /srv/geo-activity-playground
docker compose up -d
```

This will start the webserver on your local host: `http://127.0.0.1:5000/`.  
If you want to open GAP to your local network, use `"5000:5000"` in the `ports` section.  

Note that port 5000 may not be available on macOS because of AirPlay, so you can map to another host port e.g. `"127.0.0.1:8000:5000"` in the `ports` section.  
Then you can open `http://127.0.0.1:8000/` in your browser.  

## Stopping the container

You can temporarily stop the container (it restarts on reboot with the option `restart: unless-stopped`) with:
```bash
docker stop geo-activity-playground
```

and start again with:

```bash
docker start geo-activity-playground
```

To permanently stop the docker compose stack, use:

```bash
cd /srv/geo-activity-playground
docker compose down
```

## Updating the image and redeploy the container

```bash
cd /srv/geo-activity-playground
docker compose pull
docker compose up -d --force-recreate
```
