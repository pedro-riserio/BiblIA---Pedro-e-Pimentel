# BiblIA - Companheira de Fé Inteligente

## Sobre o Projeto

BiblIA é uma aplicação web que utiliza inteligência artificial para responder perguntas relacionadas à Bíblia. A aplicação permite que usuários registrados façam perguntas e recebam respostas baseadas em conhecimento bíblico, mantendo um histórico de conversas para cada usuário.

## Funcionalidades

- **Sistema de Autenticação**: Cadastro e login de usuários
- **Interação com IA**: Interface para fazer perguntas e receber respostas
- **Histórico de Conversas**: Armazenamento de perguntas e respostas por usuário
- **Design Responsivo**: Interface adaptável para diferentes dispositivos

## Tecnologias Utilizadas

- **Backend**: Python com Flask
- **Frontend**: HTML, CSS, JavaScript
- **IA**: Google Gemini API
- **Armazenamento**: JSON para dados de usuários e histórico

## Como Executar Localmente

1. Clone o repositório:
   ```
   git clone https://github.com/seu-usuario/biblia.git
   cd biblia
   ```

2. Instale as dependências:
   ```
   pip install -r requirements.txt
   ```

3. Configure as variáveis de ambiente:
   - Obtenha uma chave API Gemini em [Google AI Studio](https://makersuite.google.com/app/apikey)
   - Crie um arquivo `.env` baseado no `.env.example`
   - Adicione sua chave API Gemini e outras configurações no arquivo `.env`

4. Execute a aplicação:
   ```
   python app.py
   ```

5. Acesse a aplicação em seu navegador:
   ```
   http://localhost:5000
   ```

## Estrutura do Projeto

- `app.py`: Arquivo principal da aplicação Flask
- `templates/`: Diretório contendo os arquivos HTML
  - `index.html`: Página principal da aplicação
  - `login.html`: Página de login
  - `cadastro.html`: Página de cadastro
- `static/`: Diretório para arquivos estáticos
  - `style.css`: Estilos da aplicação
  - `img/`: Diretório para imagens
- `usuarios.json`: Arquivo para armazenamento de dados dos usuários

## Hospedagem

A aplicação está configurada para ser facilmente hospedada em plataformas como:

- [Heroku](https://www.heroku.com/)
- [PythonAnywhere](https://www.pythonanywhere.com/)
- [Render](https://render.com/)
- [Railway](https://railway.app/)

## Contribuições

Contribuições são bem-vindas! Sinta-se à vontade para abrir issues ou enviar pull requests com melhorias.

## Licença

Este projeto está licenciado sob a licença MIT - veja o arquivo LICENSE para mais detalhes.