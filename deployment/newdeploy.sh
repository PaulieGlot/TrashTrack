docker run --interactive --tty --rm \
    -v "$(pwd)/.buildozer_global_cache":/home/user/.buildozer \
    -v "$(pwd)":/home/user/hostcwd \
    -w /home/user/hostcwd/deployment \
    kivy/buildozer android debug