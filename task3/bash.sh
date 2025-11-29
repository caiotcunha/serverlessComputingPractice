#!/bin/bash

#delete anterior configurations
kubectl delete configmap --all &&
kubectl delete deployment --all &&

#create configmap for python file
kubectl create configmap pyfile --from-file pyfile=/home/caiocunha/tp3/task1/usermodule.py --output yaml > /home/caiocunha/tp3/task3/k8s/configmap.pyfile.yaml &&

kubectl create configmap outputkey \
  --from-literal REDIS_OUTPUT_KEY=2020006434-proj3-output \
  --output yaml > /home/caiocunha/tp3/task3/k8s/configmap.outputkey.yaml &&


kubectl create configmap redis-config \
    --from-literal=REDIS_INPUT_KEY=metrics \
    --from-literal=REDIS_MONITORING_PERIOD=15 \
    --from-literal=FUNCTION_HANDLER=handlerNew \
    --output yaml > /home/caiocunha/tp3/task3/k8s/redis.configmap.yaml &&

kubectl create configmap zipfile \
  --from-file=zipfile.zip=/home/caiocunha/tp3/task3/zipfile.zip -n caiocunha \
  --output yaml > /home/caiocunha/tp3/task3/k8s/configmap.zipfile.yaml &&

kubectl apply -f /home/caiocunha/tp3/task3/k8s/runtime.deployment.yaml

