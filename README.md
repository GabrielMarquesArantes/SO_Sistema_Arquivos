# Sistema de Gerenciamento de Arquivos Simulado

Este projeto é uma simulação de um sistema de arquivos baseado em **inodes** e **blocos**, implementado em Python. Ele recria operações comuns de sistemas de arquivos como criação, exclusão e manipulação de arquivos e diretórios, além de gerenciamento de espaço de armazenamento em um disco simulado.

---

## Estrutura do Sistema

### Componentes Principais

1. **Inodes:**
   - Representam arquivos ou diretórios no sistema.
   - Contêm informações como:
     - Nome do arquivo/diretório.
     - Propriedades de permissão, dono e criador.
     - Ponteiros para os blocos de dados armazenados.

2. **Blocos:**
   - Espaços de 4 KB onde os dados dos arquivos são armazenados.

3. **Sistema de Arquivos:**
   - Simulado pelo arquivo `os.txt` (256 MB).
   - Estrutura dividida em:
     - Espaço para controle de alocação (bits).
     - Inodes.
     - Blocos de dados.

---

## Funcionalidades

1. **Criação de Arquivos e Diretórios:**
   - Cria arquivos e diretórios, incluindo o diretório raiz `/` na inicialização.

2. **Navegação por Caminhos:**
   - Localiza inodes com base em caminhos (ex.: `/home/user/documento.txt`).

3. **Adicionação e Remoção de Conteúdo:**
   - Divide o conteúdo em blocos de 4 KB e associa-os ao inode correspondente.

4. **Gerenciamento de Espaço:**
   - Aloca espaço livre para novos arquivos.
   - Remove blocos inutilizados.

5. **Atualização de Acessos:**
   - Mantém registros de tempos de acesso e modificação.

---

## Estrutura do Código

### Arquivo Principal: `StorageManager`

Esta classe é o coração do sistema. Principais métodos:

#### Inicialização

```python
__init__(self):
```
- Configura a estrutura do "disco".
- Define espaços para inodes e blocos de dados.

#### Criação do Sistema de Arquivos

```python
create_os_file(self):
```
- Inicializa o arquivo `os.txt`.
- Cria o inode do diretório raiz `/`.

#### Adição de Conteúdo

```python
add_content_to_inode(self, inode, content):
```
- Divide o conteúdo em blocos de 4 KB e salva no "disco".

#### Navegação por Diretórios

```python
get_inode_from_path(self, path_list, inode_parent):
```
- Localiza inodes com base em caminhos hierárquicos.

#### Remoção de Conteúdo

```python
remove_content_of_inode_from_memory(self, inode):
```
- Limpa os blocos de dados associados a um inode.

#### Criação de Arquivos/Diretórios

```python
create_file(self, file_path, parent_folder, owner, is_dir, update_time_access_if_already_exists=True):
```
- Cria um inode para um arquivo ou diretório.
- Adiciona o inode ao diretório pai.

---

## Exemplo de Comandos no Terminal

Abaixo estão alguns exemplos de comandos que podem ser utilizados no sistema:

### Criar um diretório
```bash
mkdir novo_diretorio
```

### Remover um diretório
```bash
rmdir novo_diretorio
```

### Listar o conteúdo de um diretório
```bash
ls
```

### Trocar de diretório
```bash
cd novo_diretorio
```
