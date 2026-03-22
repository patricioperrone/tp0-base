#!/bin/bash
respuesta=$(docker run --rm --network=tp0_testing_net --entrypoint sh subfuzion/netcat -c 'printf "T" | nc -w 1 server 12345')

if [ "$respuesta" = "T" ]; then
  echo "action: test_echo_server | result: success"
  exit 0
else
  echo "action: test_echo_server | result: fail"
  exit 1
fi