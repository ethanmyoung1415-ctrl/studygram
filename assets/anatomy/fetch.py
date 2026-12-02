import hashlib,json,pathlib,urllib.request
base=pathlib.Path(__file__).resolve().parent
out=base/'cache'
out.mkdir(exist_ok=True)
for item in json.loads((base/'sources.json').read_text())['assets']:
    dest=out/item['file']
    if not dest.exists() or hashlib.md5(dest.read_bytes()).hexdigest()!=item['md5']:
        with urllib.request.urlopen(item['url'],timeout=90) as response:
            data=response.read(20_000_001)
        assert len(data)<=20_000_000,'Unexpected asset size'
        assert hashlib.md5(data).hexdigest()==item['md5'],'Asset checksum mismatch'
        dest.write_bytes(data)
    print(item['id'],dest.stat().st_size,item['attribution'])
