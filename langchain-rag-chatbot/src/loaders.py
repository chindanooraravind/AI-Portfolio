from langchain_community.document_loaders import DirectoryLoader

def load_documents(path:str):
    loader=DirectoryLoader(
        path,
        glob="**/*_policy.txt"
    )
    return loader.load()

