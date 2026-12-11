"""Package tracked source, DOCX, SQL and the built WAR; omit all caches and local secrets."""
from pathlib import Path
import subprocess,zipfile
root=Path(__file__).resolve().parents[1]
out=root.parent/'TroGan_NopBai.zip'
files=subprocess.check_output(['git','ls-files','-z'],cwd=root).decode('utf-8').split('\0')
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
    for name in filter(None,files):z.write(root/name,'TroGan/'+name)
    war=root/'target/tro-gan.war'
    if not war.is_file():raise SystemExit('Run mvn package before packaging.')
    z.write(war,'TroGan/build/tro-gan.war')
with zipfile.ZipFile(out) as z:
    assert z.testzip() is None
    names=z.namelist()
    assert not any('/.runtime/' in n or '/.m2/' in n or '/.git/' in n for n in names)
    assert all('TroGan/'+name in names for name in ['pom.xml','database/tro_gan.sql','docs/TroGan_MoTaChucNang_PhanCong.docx'])
print(out, out.stat().st_size, 'bytes; ZIP integrity OK')
