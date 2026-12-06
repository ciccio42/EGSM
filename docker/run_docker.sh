#! /bin/bash

# Run container with name DOCKER_NAME, open a terminal, mount the folder algorithm, give name gpsm_container to the container
DOCKER_NAME="egsm"


docker rm -f egsm_container

docker run --name egsm_container --rm -v  /home/frosa/graph-matching-analysis:/graph-matching-analysis -v /mnt/extra24g/frosa/dataset:/dataset --gpus all -it --detach-keys=ctrl-d $DOCKER_NAME /bin/bash
