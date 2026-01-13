FROM ubuntu:latest
LABEL authors="maxli"

ENTRYPOINT ["top", "-b"]