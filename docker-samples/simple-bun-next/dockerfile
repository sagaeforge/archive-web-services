FROM oven/bun:latest

RUN mkdir -p /usr/app
WORKDIR /usr/app

# Install dependencies based on the preferred package manager
COPY ./ ./

RUN bun install
RUN bun run build

EXPOSE 3000

CMD ["bun", "start"]