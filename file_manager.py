"""
Operações sobre arquivos:

    - Criar arquivo (touch arquivo)
    - Remover arquivo (rm arquivo)
    - Criar um arquivo já adicionando conteúdo (echo "conteúdo legal" > arquivo)
    - Adicionar conteúdo a um arquivo existente ou criá-lo caso não exista (echo "conteudo legal" >> arquivo)
    - Ler arquivo (cat arquivo)
    - Copiar arquivo (cp arquivo1 arquivo2)
    - Renomear/mover arquivo (mv arquivo1 arquivo2)
    - Criar links entre arquivos (ln -s arquivoOriginal link)
"""
from inode import INode


class FileManager:

    def __init__(self, storage_manager):

        self.storage_manager = storage_manager
        
        self.root = None # é importante manter a referencia da root para acesso absoluto

        # Dados de acesso atual
        self.current_inode = None
        self.current_inode_tree = []
        self.owner = "Pedro"

    def start(self):

        self.root = self.storage_manager.get_root()
        self.current_inode = self.root
        self.current_inode_tree.append(self.root)

    def get_initial_inode_of_path(self, file_path):
        if file_path.startswith('/'):
            return self.root
        
        return self.current_inode

    def list_directory(self, directory):
        
        print("list_directory")
        directory_paths = directory.split("/")

        inode = self.storage_manager.get_inode_from_path(directory_paths,
         self.get_initial_inode_of_path(directory))

        if inode == None:
            return "Falha: O arquivo não existe"

        if not inode.is_dir:
            print("Erro: não é um diretório -> ", directory)
            return [inode]
        
        #print("print from",inode.file_name)
        def print_inode(inode):
            if inode.file_name == "..":
                return
            print(inode.file_name)

        self.storage_manager.get_inodes_from_dir(inode, print_inode, 
        #True
        self.current_inode.file_name == "/"
        )

    def print_file_content(self, file_path):

        path_list = file_path.split("/")
        
        inode = self.storage_manager.get_inode_from_path(path_list, 
        self.get_initial_inode_of_path(file_path))
        
        if inode == None:
            print("Erro: Arquivo não existe")
            return
        if inode.is_dir:
            print("Erro: caminho é um diretório, não um arquivo")
            return
        
        content = self.storage_manager.get_content_from_inode(inode)

        content_str = ""

        for content_value in content:

            content_str += content_value.decode('utf-8')
 
        print(content_str)

    def create_file_with_content(self, file_path, content):
        # M
        
        inode = self.create_file(file_path, False)

        #print("inode last block occupy index", inode.last_block_occupy_index)
        self.storage_manager.set_content_to_inode(inode, content)
    
    def append_content_to_file_or_create(self, file_path, content):
        inode = self.create_file(file_path, False)
        self.storage_manager.add_content_to_inode(inode, content)

    def get_file_content(self, file_path):

        directory_paths = file_path.split("/")

        inode = self.storage_manager.get_inode_from_path(directory_paths, 
        self.get_initial_inode_of_path(file_path))

        content = self.storage_manager.get_content_from_inode(inode)

        if content == None:
            pass
            return
        
        appended_content = "".join(content)

        print(appended_content)


    def remove_file(self, file_path, dir_only=False):

        
        directory_paths = file_path.split("/")
        print("remove ", directory_paths)
        inode, parent = self.storage_manager.get_inode_from_path_and_their_parent(directory_paths,
        self.get_initial_inode_of_path(file_path))

        if inode == None:
            print("Erro! Arquivo não encontrado!")
            return

        if not dir_only and inode.is_dir:
            print("rm não pode apagar diretórios!")
            return
        if inode.is_dir and len(inode.blocks) != 1:
            print("Não é possível remover um diretório não-vazio")
            return
        
        if dir_only and not inode.is_dir:
            print("rmdir não pode apagar arquivos!")
            return


        self.storage_manager.remove_inode_from_folder(inode, parent)
        self.storage_manager.remove_inode_from_memory(inode)
        


    def cd_directory(self, file_path):
 
        def move_in_tree(inode):
            
            if inode.is_dir == False:
                raise Exception("Erro! Tentou entrar em arquivo") 
            
            if inode.file_name == "..":
                self.current_inode_tree.remove(self.current_inode_tree[-1])
            else:
                self.current_inode_tree.append(inode)
            
            self.current_inode = self.current_inode_tree[-1]
                
        file_path_list = file_path.split("/")
        new_current_directory = self.storage_manager.get_inode_from_path(
            file_path_list, self.get_initial_inode_of_path(file_path),
            on_move_folder=move_in_tree 
            )


        if new_current_directory == None:
            print("Erro! Caminho não encontrado")
            return
        
        
        #self.current_inode = new_current_directory
        
    def move_file(self, file_path, new_file_path, remove_origin=True):
        
        
        file_path_list = file_path.split("/")
        
        new_file_path_list = new_file_path.split("/")

        print("loading from_inode")
        from_inode, from_parent, = self.storage_manager.get_inode_from_path_and_their_parent(file_path_list, 
        self.get_initial_inode_of_path(file_path))

        if from_inode == None:
            print("Erro! Arquivo não encontrado")
            return

        print("loading to_inode")
        to_inode, to_parent = self.storage_manager.get_inode_from_path_and_their_parent(new_file_path_list,
        self.get_initial_inode_of_path(new_file_path))

        if to_inode == None:
            print("loading to_parent from non-existent")
            to_parent = self.storage_manager.get_inode_from_path(new_file_path_list[:-1],
        self.get_initial_inode_of_path(new_file_path))
            
            
        if to_parent == None:
            print("Erro! Pasta não existe!")
            return
        print("calling remove_ from_inode")

        if remove_origin:
            self.storage_manager.remove_inode_from_folder(from_inode, from_parent)

        if to_inode != None:  
            print("calling remove_ to_inode")
            self.storage_manager.remove_inode_from_folder(to_inode, to_parent)
            self.storage_manager.remove_inode_from_memory(to_inode)
        
        if remove_origin:
            from_inode.file_name = new_file_path_list[-1]
            print("new file name", new_file_path_list[-1]) 
            self.storage_manager.add_inode_to_folder_inode(from_inode, to_parent) 
            self.storage_manager._put_inode_in_memory(from_inode, False)
        else:

            print("copied file name", new_file_path_list[-1]) 
            copied_inode = self.storage_manager.create_copy(from_inode, new_file_path_list[-1])
            
            self.storage_manager.add_inode_to_folder_inode(copied_inode, to_parent)

    def print_current_tree(self):


        for inode in self.current_inode_tree:
            print(inode.file_name, end="")
            #if inode != self.current_inode_tree[-1] and (inode != self.current_inode_tree[0] and len(self.current_inode_tree) == 1):
            if inode.file_name != "/" and inode != self.current_inode_tree[-1]:
                print("/", end="")
                
        print(" ", end="")

    def create_file(self, file_path, is_dir):

        #print("create file")
        if file_path == "":
            return "ERRO: caminho vazio"
        directory_paths = file_path.split("/")
        return self.storage_manager.create_file(directory_paths, self.current_inode, 
        self.owner, 
        is_dir,
        update_time_access_if_already_exists=not is_dir)
