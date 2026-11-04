CONTAINER="buildozer-dev"

mkdir -p "$(pwd)/.buildozer_global_cache"

docker rm -f $CONTAINER 2>/dev/null

docker run -d --name $CONTAINER \
    -v "$(pwd)":/app \
    -v "$(pwd)/.buildozer_global_cache":/root/.buildozer \
    -w /app \
    ubuntu:24.04 tail -f /dev/null

docker exec -it $CONTAINER bash "deployment/make_apk.sh"
