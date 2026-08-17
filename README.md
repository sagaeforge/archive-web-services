# docker build

docker build -t my-simple-next .

# docker run

docker run -dit --name simple-next -p 8129:3000 my-simple-next@latest

# docker 커밋

docker stop simple-next
docker rm -rf simple-next
docker run -dit --name simple-next -p 8129:3000 my-simple-next:latest
