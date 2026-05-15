from opensearchpy import OpenSearch

class OpensearchClient:
  def __init__(self, host:str):
    self._host = host
    self._client = None

  def get_client (self):
    if self._client is None:
      self._client = OpenSearch(
        hosts = [self._host],
        http_compress = True, # enables gzip compression for request bodies
        timeout=30, # default is 10s
        max_retries=3, # default is 3
        retry_on_timeout=True # default is False
      )
    return self._client
  
  def close(self):
    if self._client is not None:
      self._client.transport.close()
      self._client = None

  def run_query(self, index: str, body: dict, routing: str = None):
    client = self.get_client()
    params = {}
    if routing:
        params['routing'] = routing
    response = client.search(index=index, body=body, params=params)
    return response