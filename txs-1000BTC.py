import requests
import time
BASE_URL = "https://blockstream.info/api"
SATOSHI_TO_BTC = 100_000_000
THRESHOLD_BTC = 1000
def get_latest_block_height():
   return int(requests.get(f"{BASE_URL}/blocks/tip/height").text)
def get_block_hash(height):
   return requests.get(f"{BASE_URL}/block-height/{height}").text
def get_block_transactions(block_hash):
   txs = []
   url = f"{BASE_URL}/block/{block_hash}/txs"
   while url:
       res = requests.get(url)
       if res.status_code != 200:
           break
       txs += res.json()
       # Paginação (próxima página de txs)
       url = res.links.get('next', {}).get('url')
   return txs
def get_total_output_btc(tx):
   total_sats = sum(out['value'] for out in tx['vout'])
   return total_sats / SATOSHI_TO_BTC
def extract_addresses(vouts):
   addresses = []
   for out in vouts:
       if 'scriptpubkey_address' in out:
           addresses.append(out['scriptpubkey_address'])
   return addresses
def process_block(height):
   block_hash = get_block_hash(height)
   print(f"Processando bloco {height}...")
   transactions = get_block_transactions(block_hash)
   big_txs = []
   for tx in transactions:
       amount_btc = get_total_output_btc(tx)
       if amount_btc >= THRESHOLD_BTC:
           big_txs.append({
               'txid': tx['txid'],
               'block_height': height,
               'amount_btc': amount_btc,
               'to_addresses': extract_addresses(tx['vout']),
           })
   return big_txs
def main():
   latest_height = get_latest_block_height()
   # Exemplo: processar os 5 blocos mais recentes
   results = []
   for h in range(latest_height, latest_height - 5, -1):
       big_txs = process_block(h)
       results.extend(big_txs)
       time.sleep(1)  # respeita a API
   # Exibe os resultados
   for tx in results:
       print(tx)
if __name__ == "__main__":
   main()