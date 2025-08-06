#!/bin/sh

echo "Waiting for RabbitMQ to be ready..."

until nc -z rabbitmq 5672; do
  echo "RabbitMQ not ready. Waiting..."
  sleep 2
done

echo "RabbitMQ is ready. Starting app..."
exec "$@"

