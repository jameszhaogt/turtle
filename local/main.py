import asyncio
from local.core.engine import Engine


def main():
    engine = Engine()
    
    try:
        asyncio.run(engine.run())
    except KeyboardInterrupt:
        print("\n正在停止...")
        asyncio.run(engine.stop())


if __name__ == "__main__":
    main()
