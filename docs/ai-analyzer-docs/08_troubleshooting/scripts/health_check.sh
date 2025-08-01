#!/bin/bash
# Service health check script

SERVICES=("ingestion-service" "analysis-service" "reporting-service")
NAMESPACE="analyzer-prod"

echo "Checking service health..."

for service in "${SERVICES[@]}"; do
    echo -n "Checking $service: "

    # Check pod status
    READY=$(kubectl get deployment $service -n $NAMESPACE -o jsonpath='{.status.readyReplicas}')
    DESIRED=$(kubectl get deployment $service -n $NAMESPACE -o jsonpath='{.spec.replicas}')

    if [ "$READY" == "$DESIRED" ]; then
        echo "✓ Healthy ($READY/$DESIRED replicas)"
    else
        echo "✗ Unhealthy ($READY/$DESIRED replicas)"
    fi

    # Check endpoint health
    kubectl exec -it deployment/$service -n $NAMESPACE -- curl -s http://localhost:8000/health || echo "Health check failed"
done

# Check external dependencies
echo -e "\nChecking external dependencies..."
echo -n "PostgreSQL: "
kubectl exec -it deployment/postgres -n $NAMESPACE -- pg_isready || echo "✗ Down"

echo -n "Redis: "
kubectl exec -it deployment/redis -n $NAMESPACE -- redis-cli ping || echo "✗ Down"
