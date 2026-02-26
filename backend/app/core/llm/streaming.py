import json


class SSEFormatter:
    @staticmethod
    def format_data(data: dict) -> str:
        return f"data: {json.dumps(data, ensure_ascii=False)}\n\n"

    @staticmethod
    def format_done() -> str:
        return "data: [DONE]\n\n"

    @staticmethod
    def format_error(message: str) -> str:
        return f"data: {json.dumps({'error': message}, ensure_ascii=False)}\n\n"

    @staticmethod
    def format_chunk(content: str) -> str:
        return SSEFormatter.format_data({"content": content})

    @staticmethod
    def format_sources(sources: list[dict]) -> str:
        return SSEFormatter.format_data({"sources": sources})

    @staticmethod
    def format_metadata(metadata: dict) -> str:
        return SSEFormatter.format_data({"metadata": metadata})
