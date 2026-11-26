from fastapi import FastAPI, status

app = FastAPI(
    title="SASYAPĀLA AI",
    description="AI-powered agricultural assistant",
    version="0.1.0",
)

@app.get('/')
def root():
    return {'message': ' || Har Har Mahadev || Sitaram || '}

@app.get('/health')
def health():
    return {'message': {
        'status': status.HTTP_200_OK
    }}