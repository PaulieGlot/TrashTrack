CONTAINER="buildozer-dev"

if [ ! "$(docker ps -q -f name=^${CONTAINER}$)" ]; then
    docker rm -f $CONTAINER 2>/dev/null
    docker run -d --name $CONTAINER -v "$(pwd)":/app -w /app ubuntu:latest tail -f /dev/null
fi

docker exec -it $CONTAINER bash "deployment/make_apk.sh"
