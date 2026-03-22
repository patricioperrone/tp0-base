#!/bin/bash
respuesta=$(echo T | docker run --rm -i --network=tp0_testing_net subfuzion/netcat server 12345)
if [ "$respuesta" = "T" ]; then
  echo "action: test_echo_server | result: success"
  exit 0
else
  echo "action: test_echo_server | result: fail"
  exit 1
fi