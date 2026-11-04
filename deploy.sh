CONTAINER="buildozer-dev"

mkdir -p "$(pwd)/.buildozer_global_cache"

if [ ! "$(docker ps -q -f name=^${CONTAINER}$)" ]; then
    docker rm -f $CONTAINER 2>/dev/null

    docker run -d --name $CONTAINER \
        -v "$(pwd)":/app \
        -v "$(pwd)/.buildozer_global_cache":/root/.buildozer \
        -w /app \
        ubuntu:latest tail -f /dev/null
fi

docker exec -it $CONTAINER bash "deployment/make_apk.sh"