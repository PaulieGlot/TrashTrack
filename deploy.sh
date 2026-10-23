sudo groupadd docker
sudo usermod -aG docker $USER
newgrp docker
docker run -it --rm -v "$(pwd)":/app -w /app ubuntu:latest bash -c "bash make_apk.sh"