from remote.api.server import app

if __name__ == "__main__":
    import uvicorn
    import yaml
    
    with open("remote/config/server.yaml", "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)
    
    uvicorn.run(
        "remote.api.server:app",
        host=config["server"]["host"],
        port=config["server"]["port"],
        reload=False
    )
