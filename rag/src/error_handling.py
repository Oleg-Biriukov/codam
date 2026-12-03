ERROR_DESCRIPTIONS: dict[str, str] = {
    # files and paths
    "FileNotFoundError": "File or folder not found. Check the path and run from the project root.",
    "NotADirectoryError": "A folder was expected but a file was given.",
    "IsADirectoryError": "A file was expected but a folder was given.",
    "PermissionError": "No permission to read or write this path.",
    "UnicodeDecodeError": "File is not valid UTF-8 text.",
    "OSError": "System I/O error (disk full, quota exceeded, invalid path).",
    # data and validation
    "JSONDecodeError": "Malformed JSON file.",
    "ValidationError": "Data does not match the expected model (missing or wrong fields).",
    "KeyError": "A required key is missing in the data.",
    "IndexError": "Index out of range (empty list or wrong offset).",
    "TypeError": "Wrong argument type (for example k or the query is not the expected type).",
    "ValueError": "Invalid value (empty query, k <= 0, bad chunk size or overlap).",
    "ZeroDivisionError": "Division by zero (empty dataset or empty range).",
    # imports and environment
    "ModuleNotFoundError": "A dependency is missing. Run 'uv sync'.",
    "ImportError": "A dependency failed to import. Run 'uv sync'.",
    "MemoryError": "Out of memory.",
    "OutOfMemoryError": "Out of memory while running the model.",
    "RuntimeError": "Runtime failure in torch or transformers (memory, shape, device).",
    # network and model download
    "LocalEntryNotFoundError": "Model not in the local cache and download is not possible.",
    "OfflineModeIsEnabled": "Offline mode is on and the model is not cached.",
    "RepositoryNotFoundError": "Model repository not found on the Hugging Face Hub.",
    "HfHubHTTPError": "Hugging Face Hub request failed.",
    "ConnectionError": "Network connection failed.",
    "TimeoutError": "Operation timed out.",
    # pydantic
    "ValidationError": "Data does not match the model (missing field, wrong type, bad value, or invalid JSON).",
    "PydanticUserError": "Wrong use of pydantic in the code (model definition or usage bug).",
    "PydanticUndefinedAnnotation": "A type in a model could not be resolved (forward reference or missing import).",
    "PydanticSchemaGenerationError": "Pydantic cannot build a schema for a field type.",
    "PydanticImportError": "A removed or moved pydantic feature was imported.",
    "PydanticInvalidForJsonSchema": "A model cannot be converted to a JSON schema.",
    "PydanticSerializationError": "Model could not be serialized to JSON.",
    "PydanticSerializationUnexpectedValue": "A field value does not match its declared type during serialization."
}


def look_up_error(errors: BaseException):
    for cls in type(errors).__mro__:
        text = ERROR_DESCRIPTIONS.get(cls.__name__)
        if text:
            return f"{cls.__name__} -> {text}"
    return f"unexpected error.({type(errors).__name__})"
