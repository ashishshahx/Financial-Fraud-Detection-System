"""Test API endpoints."""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.backend.database import init_db
from app.backend.main import create_app
from httpx import AsyncClient, ASGITransport

app = create_app()

# ASGITransport doesn't run lifespan events, so init the DB manually
init_db()

async def test():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url='http://test') as client:
        # Test health endpoint
        r = await client.get('/api/v1/health')
        print(f'Health: {r.status_code} - {r.json()}')

        # Test single prediction
        transaction = {
            'type': 'TRANSFER',
            'amount': 50000.0,
            'oldbalanceOrg': 50000.0,
            'newbalanceOrig': 0.0,
            'oldbalanceDest': 0.0,
            'newbalanceDest': 50000.0,
            'nameOrig': 'C123456789',
            'nameDest': 'M987654321',
        }
        r = await client.post('/api/v1/predict', json=transaction)
        print(f'Predict: {r.status_code} - {r.json()}')

        # Test single prediction with history
        r = await client.post('/api/v1/predict?save_history=true', json=transaction)
        print(f'Predict+history: {r.status_code} - {r.json()}')

        # Test batch prediction
        batch = {
            'transactions': [
                transaction,
                {
                    'type': 'PAYMENT',
                    'amount': 100.0,
                    'oldbalanceOrg': 1000.0,
                    'newbalanceOrig': 900.0,
                    'oldbalanceDest': 5000.0,
                    'newbalanceDest': 5100.0,
                },
            ]
        }
        r = await client.post('/api/v1/predict/batch', json=batch)
        print(f'Batch: {r.status_code} - {r.json()}')

        # Test history
        r = await client.get('/api/v1/history')
        print(f'History: {r.status_code} - {r.json()}')

        # Test reviewer feedback on the saved prediction
        pid = r.json()['items'][0]['prediction_id']
        r = await client.post(f'/api/v1/history/{pid}/feedback',
                              json={'is_fraud': False, 'notes': 'verified legit'})
        print(f'Feedback: {r.status_code} - {r.json()}')
        r = await client.post('/api/v1/history/nonexistent-id/feedback',
                              json={'is_fraud': False})
        print(f'Feedback 404: {r.status_code} - {r.json()}')

        # Test validation error (missing field)
        r = await client.post('/api/v1/predict', json={'type': 'TRANSFER'})
        print(f'Validation error: {r.status_code} - {r.json()}')

asyncio.run(test())
print('All tests completed.')
