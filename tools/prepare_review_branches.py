"""Create three independent review snapshots without changing the working checkout.

Only run during the initial handoff. Existing refs are never overwritten.
"""
from pathlib import Path
import os,subprocess,tempfile
ROOT=Path(__file__).resolve().parents[1]
def git(*args,env=None):return subprocess.check_output(['git',*args],cwd=ROOT,env=env,text=True,encoding='utf-8').strip()
base=git('rev-parse','review/base')
groups={
    'review/hoa-catalog':['src/main/java/vn/trogan/dao/RoomDao.java','src/main/java/vn/trogan/web/CatalogServlet.java','src/main/webapp/WEB-INF/views/home.jsp','src/main/webapp/WEB-INF/views/detail.jsp','src/main/webapp/WEB-INF/views/cards.jspf','src/main/webapp/assets/style.css','src/main/webapp/assets/room.svg'],
    'review/hieu-auth':['src/main/java/vn/trogan/dao/UserDao.java','src/main/java/vn/trogan/security/Passwords.java','src/main/java/vn/trogan/security/SecurityFilter.java','src/main/java/vn/trogan/service/Validation.java','src/main/java/vn/trogan/web/AuthServlet.java','src/main/webapp/WEB-INF/views/login.jsp','src/main/webapp/WEB-INF/views/register.jsp'],
    'review/nhu-y-management':['src/main/java/vn/trogan/service/RoomService.java','src/main/java/vn/trogan/web/AccountServlet.java','src/main/java/vn/trogan/web/AdminServlet.java','src/main/webapp/WEB-INF/views/form.jsp','src/main/webapp/WEB-INF/views/mine.jsp','src/main/webapp/WEB-INF/views/admin.jsp','src/main/webapp/WEB-INF/views/favorites.jsp','src/main/webapp/assets/app.js','database/tro_gan.sql']
}
for branch,files in groups.items():
    exists=subprocess.run(['git','show-ref','--verify','--quiet','refs/heads/'+branch],cwd=ROOT)
    if exists.returncode==0:raise SystemExit(f'Ref already exists: {branch}; refusing to overwrite')
    index=ROOT/'.runtime'/('review-'+branch.split('/')[-1]+'.index')
    env=dict(os.environ,GIT_INDEX_FILE=str(index))
    git('read-tree',base,env=env);git('add','--',*files,env=env)
    tree=git('write-tree',env=env)
    commit=git('commit-tree',tree,'-p',base,'-m','review: '+branch.split('/')[-1]+' scope (generated handoff, shared app runs on main)',env=env)
    git('branch',branch,commit)
    print(branch,commit,len(files),'files')
