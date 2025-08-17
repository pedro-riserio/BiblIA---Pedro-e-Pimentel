import unittest
import os
import json
from app import app
from werkzeug.security import generate_password_hash

class BiblIATestCase(unittest.TestCase):
    def setUp(self):
        app.config['TESTING'] = True
        app.config['WTF_CSRF_ENABLED'] = False
        self.app = app.test_client()
        
        # Cria um arquivo de usuários de teste
        self.test_users_file = 'test_usuarios.json'
        app.config['USUARIOS_PATH'] = self.test_users_file
        
        # Cria um usuário de teste
        test_user = {
            "nome": "Usuário Teste",
            "email": "teste@example.com",
            "senha": generate_password_hash("teste123"),
            "perguntas": []
        }
        with open(self.test_users_file, 'w', encoding='utf-8') as f:
            json.dump([test_user], f)
    
    def tearDown(self):
        # Remove o arquivo de usuários de teste
        if os.path.exists(self.test_users_file):
            os.remove(self.test_users_file)
    
    def test_index_redirect_when_not_logged_in(self):
        # Verifica se a página principal redireciona para login quando não logado
        response = self.app.get('/', follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Entrar na BibLIA', response.data)
    
    def test_login_page(self):
        # Verifica se a página de login é carregada corretamente
        response = self.app.get('/login')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Entrar na BibLIA', response.data)
    
    def test_cadastro_page(self):
        # Verifica se a página de cadastro é carregada corretamente
        response = self.app.get('/cadastro')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Criar Conta', response.data)
    
    def test_login_success(self):
        # Testa login com credenciais corretas
        response = self.app.post('/login', 
                               data=json.dumps({'email': 'teste@example.com', 'senha': 'teste123'}),
                               content_type='application/json')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertTrue(data['sucesso'])
    
    def test_login_failure(self):
        # Testa login com credenciais incorretas
        response = self.app.post('/login', 
                               data=json.dumps({'email': 'teste@example.com', 'senha': 'senhaerrada'}),
                               content_type='application/json')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertFalse(data['sucesso'])

if __name__ == '__main__':
    unittest.main()