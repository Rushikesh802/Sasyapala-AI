from fastapi import FastAPI, status

from backend.api.router import router as api_router


def create_app() -> FastAPI:
    app = FastAPI(
        title="SASYAPĀLA AI",
        description="AI-powered agricultural assistant",
        version="0.1.0",
    )
    app.include_router(api_router, prefix="/v1")

    @app.get("/")
    def root() -> dict[str, str]:
        return {"message": " || Har Har Mahadev || Sitaram || "}

    @app.get("/health")
    def health() -> dict[str, dict[str, int]]:
        return {"message": {"status": status.HTTP_200_OK}}

    return app


app = create_app()
