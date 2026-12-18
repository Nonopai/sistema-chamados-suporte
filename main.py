import sqlite3
from datetime import datetime

DB='chamados.db'
def conectar():
    con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; return con
def criar_tabelas():
    with conectar() as con:
        con.execute('''CREATE TABLE IF NOT EXISTS chamados(
        id INTEGER PRIMARY KEY AUTOINCREMENT, solicitante TEXT NOT NULL, titulo TEXT NOT NULL,
        descricao TEXT, prioridade TEXT CHECK(prioridade IN ('Baixa','Média','Alta','Crítica')),
        status TEXT DEFAULT 'Aberto', criado_em TEXT, atualizado_em TEXT)''')
def abrir_chamado(solicitante,titulo,descricao,prioridade):
    agora=datetime.now().strftime('%d/%m/%Y %H:%M')
    with conectar() as con:
        cur=con.execute('INSERT INTO chamados(solicitante,titulo,descricao,prioridade,criado_em,atualizado_em) VALUES(?,?,?,?,?,?)',(solicitante,titulo,descricao,prioridade,agora,agora))
        return cur.lastrowid
def listar_chamados(status=None):
    with conectar() as con:
        if status: return con.execute('SELECT * FROM chamados WHERE status=? ORDER BY id DESC',(status,)).fetchall()
        return con.execute('SELECT * FROM chamados ORDER BY id DESC').fetchall()
def atualizar_status(chamado_id,status):
    agora=datetime.now().strftime('%d/%m/%Y %H:%M')
    with conectar() as con:
        cur=con.execute('UPDATE chamados SET status=?,atualizado_em=? WHERE id=?',(status,agora,chamado_id)); return cur.rowcount>0
def buscar(termo):
    with conectar() as con:
        return con.execute('SELECT * FROM chamados WHERE solicitante LIKE ? OR titulo LIKE ? ORDER BY id DESC',(f'%{termo}%',f'%{termo}%')).fetchall()
def relatorio():
    with conectar() as con:
        return con.execute('SELECT status,COUNT(*) total FROM chamados GROUP BY status').fetchall()
def mostrar(chamados):
    if not chamados: print('Nenhum chamado encontrado.'); return
    for c in chamados: print(f"#{c['id']} [{c['status']}] [{c['prioridade']}] {c['titulo']} - {c['solicitante']} ({c['criado_em']})")
def menu():
    criar_tabelas()
    while True:
        print('\n=== SISTEMA DE CHAMADOS DE SUPORTE ===\n1 Abrir chamado\n2 Listar chamados\n3 Atualizar status\n4 Buscar\n5 Relatório\n0 Sair')
        op=input('Escolha: ').strip()
        if op=='1':
            print('Chamado criado:',abrir_chamado(input('Solicitante: '),input('Título: '),input('Descrição: '),input('Prioridade (Baixa/Média/Alta/Crítica): ')))
        elif op=='2': mostrar(listar_chamados())
        elif op=='3': print('Atualizado.' if atualizar_status(int(input('ID: ')),input('Novo status: ')) else 'Não encontrado.')
        elif op=='4': mostrar(buscar(input('Buscar: ')))
        elif op=='5':
            for r in relatorio(): print(r['status'],r['total'])
        elif op=='0': break
if __name__=='__main__': menu()
