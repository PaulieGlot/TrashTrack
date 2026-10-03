sudo apt-get update && sudo apt-get install -y autoconf automake libtool
sudo dpkg --add-architecture i386
sudo apt-get update
sudo apt-get install -y \
  build-essential git python3-dev ccache libncurses5:i386 \
  libstdc++6:i386 libgtk2.0-0:i386 libpangox-1.0-0:i386 \
  libsdl1.2debian:i386 libgstreamer0.10-0:i386 \
  libgstreamer-plugins-base0.10-0:i386 zlib1g:i386 \
  openjdk-17-jdk unzip libffi-dev libssl-dev patchelf
pip install --upgrade pip
pip install cython buildozer
buildozer android debug
