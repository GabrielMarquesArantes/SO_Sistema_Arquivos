"""
Operações sobre diretórios:

    - Criar diretório (mkdir diretorio)
    - Remover diretório (rmdir diretorio) - só funciona se diretório estiver vazio
    - Listar o conteúdo de um diretório (ls diretório)
    - Trocar de diretório (cd diretorio)
        * Não esquecer dos arquivos especiais . e .. 
    - Renomear/mover diretório (mv diretorio1 diretorio2)

    - Criar links entre diretório (ln -s arquivoOriginal link)
"""
import os # usado apenas para a criação, escrita e leitura do os.txt
from inode import INode
import time

class StorageManager:

    def __init__(self):

        self.os_filename = "os.txt"
        # First we have inode flags, then we have block flags in memory
        self.number_of_inodes_in_memory = 30000
        self.number_of_blocks_in_memory = 60000
        
        self.size_of_inode = 1605

        self.start_of_inode_space = self.number_of_blocks_in_memory + self.number_of_inodes_in_memory
        self.end_of_inode_space = self.start_of_inode_space + self.number_of_inodes_in_memory * self.size_of_inode
        
        self.start_of_block_space = self.end_of_inode_space 
        self.end_of_block_space = self.start_of_block_space + self.number_of_blocks_in_memory * 4096
    
    
    def create_os_file(self):
        # os.txt deve ser separado de forma a ter:
        # * Espaço que represente em 0 ou 1 quais espaços de inode estão sendo usados
        # * Espaço que represente em 0 ou 1 quais espaços de bloco estão sendo usados
        # Espaço para inodes
        # Espaço para blocos 
        
        if not os.path.isfile(self.os_filename):
            # Caso o sistema operacional não exista, iniciamos ele com 256mb
            megabyte_size = 256
            
            with open(self.os_filename, "w") as file:

                filesize = megabyte_size * 1024 * 8

                file.write("\0" * filesize) 

            root = INode("/", True, 0, "emily", "emily", 0,0,0,[])
                
            self._put_inode_in_memory(root, True)

  
    def get_root(self):
        """
        Returns root directory
        """
        return self.get_inode_from_index(0)


    def add_inode_to_folder_inode(self, inode, inode_parent):

        parent_to_set = inode_parent
         

        while parent_to_set.next_inode != 0:
            
            if len(parent_to_set.blocks) < 16:
                break  
            parent_to_set = self.get_inode_from_index(parent_to_set.next_inode)
        
        if len(parent_to_set.blocks) == 16:
            index = self._get_allocable_space_for_new_inode()
            new_folder = INode(parent_to_set.file_name, True, index, parent_to_set.creator,
            parent_to_set.owner, parent_to_set.file_size, parent_to_set.creation_moment, 
            parent_to_set.last_access_moment, parent_to_set.access_permissions, 
            parent_to_set.last_block_occupy_index, next_inode=0, blocks=None)

            new_folder.blocks.append(inode.index)
            self._put_inode_in_memory(new_folder, True)
            parent_to_set.next_inode = index
            self._put_inode_in_memory(parent_to_set, False)
            return
 

        parent_to_set.blocks.append(inode.index)
        self._put_inode_in_memory(parent_to_set, False)


    # needs parent to create the ".." file inside the  
    def create_file(self, file_path, parent_folder, owner, is_dir, update_time_access_if_already_exists=True):
        """
        create_file(self, file_path, parent_folder, owner, is_dir, update_time_access_if_already_exists=True)

        Create files to be used in the program. 
        """
        parent_inode = self.get_inode_from_path(file_path[:-1], parent_folder)

        if parent_inode == None:
            print("Error: path impossible")
            return None # path impossible (non-recursive)
        
        file_name = file_path[-1]
        inode = self.get_inode_from_path([file_name], parent_folder)

        # file already exists
        if inode != None:
            if update_time_access_if_already_exists:
                print("Warning: Arquivo já existe")
                self._put_inode_in_memory(inode, False)
                return inode
            else:
                print("Erro! Caminho já existe!")
                return None

        index = self._get_allocable_space_for_new_inode()
        if index == -1:
            print("Error: sem espaço na memória")
            return None # no space in memory

        #print("creating inode instance")
        now_in_milliseconds = int(time.time() * 1000)
         
        new_inode = INode(file_name, is_dir, index, owner, owner,
        0, now_in_milliseconds, now_in_milliseconds, [])
        #parent_inode.blocks.append(index)
        self.add_inode_to_folder_inode(new_inode, parent_inode)

        self._put_inode_in_memory(new_inode, True) 
        # cria o .. se o new_inode é uma pasta
        if is_dir:
            index = self._get_allocable_space_for_new_inode()
            if index == -1:       
                print("Error: sem espaço na memória")
                return None
            inode_representing_parent = INode("..", True, index, owner, owner, 0, 0, 0,[])
            self._put_inode_in_memory(inode_representing_parent, True)
            new_inode.add_block_index(index)
            
            self._put_inode_in_memory(new_inode, False) 

 
        self._put_inode_in_memory(parent_inode, False)  
        return new_inode
     
    
    # on_inode_found allows for other parts of the code to use this 
    # function whilst running an operation over an inode everytime 
    # a single one is found (without having to wait for all of them to load)
    def get_inodes_from_dir(self, inode_dir, on_inode_found, read_parent_inode=False):
        
        inodes = []

        blocks_to_read = (inode_dir.blocks if read_parent_inode else inode_dir.blocks[1:])
        # começa a partir do segundo elemento caso não queiramos ler ".."
        print(blocks_to_read)
        for inode_index in blocks_to_read:
            inode = self.get_inode_from_index(inode_index)

            if inode == None:
                raise Exception("Inode não encontrado")

            inodes.append(inode)
            if on_inode_found != None:
                on_inode_found(inode)
        return inodes

    def get_inode_from_path(self, path_list, inode_parent, on_move_folder=None):
        #print("path", path_list)
        result= self.get_inode_from_path_and_their_parent(path_list, 
        inode_parent,
        on_move_folder=on_move_folder
        )
        if type(result) is tuple:
            return result[0]
        return result

    # given a list of paths, returns the inode of the file corresponding
    # to that path. Otherwise, returns None.
    # if path is empty, inode_parent is the inode expected
    def get_inode_from_path_and_their_parent(self, path_list, inode_parent, 
    on_move_folder=None):

        if len(path_list) == 0 or (len(path_list) == 1 and path_list[0] == ""):
            return inode_parent  
        
        if inode_parent.is_dir == False:
            print("Erro! Tentando entra em arquivo, não é diretório!")
            return None # cant enter inside a file

        # looks through all inodes inside inode_parent, one by one,
        # untill it finds the one corresponding to the first item in 
        # path_list.  
        #print("blocks:",inode_parent.blocks) 
        
        for archive in inode_parent.blocks:
            aux1 = self.get_inode_from_index(archive)
            
            is_path = aux1.file_name == path_list[0]
            #print("aux",path_list[0],'=', aux1.file_name,'=', is_path)

            if is_path:

                if len(path_list) == 1:
                    if on_move_folder != None:
                        on_move_folder(aux1)
                    return aux1, inode_parent
                
                if on_move_folder != None:
                    on_move_folder(aux1)
                path_list = path_list[1:]
                result = self.get_inode_from_path(path_list, aux1,
                on_move_folder=on_move_folder)
                
                if type(result) is tuple:
                    return result[0], result[1] 
                else:
                    return result, aux1 # parent of result goes as second argument

        return None, inode_parent # path not found

    



    def get_content_from_inode(self, inode):
        if inode.is_dir:
            return None # Cant get file content from a folder

        total_content = []

        for block_index in inode.blocks:
            block = self._get_content_from_block_index(block_index)
            
            if inode.next_inode == 0 and inode.last_block_occupy_index != 0:
                block = block[0:inode.last_block_occupy_index]

            total_content.append(block)
        
        if inode.next_inode != 0:
            next_inode = self.get_inode_from_index(inode.next_inode)
            total_content.extend(self.get_content_from_inode(next_inode))

        return total_content

    def update_time_access_if_already_exists(self, last_access_moment): #REVISAR
        if last_access_moment != None:
            self.last_access_moment = last_access_moment
            return self.last_access_moment

    def add_content_to_inode(self, inode, content):
 
        current_range = 0

        while current_range != len(content):

            cut_range = min(len(content), current_range + 4096)

            self._add_content_to_inode(inode, content[current_range:cut_range])
            current_range = cut_range

    def set_content_to_inode(self, inode, content):

        if len(inode.blocks) != 0:
            self.remove_content_of_inode_from_memory(inode)
        
        self.add_content_to_inode(inode, content) 

    # content deve ser mais ou igual a 4096 bits (para tamanhos maiores, 
    # cortar os dados e chamar essa função repetidamente)
    def _add_content_to_inode(self, inode, content):
        
        # esse inode está cheio, ir para o próximo inode
        if inode.next_inode != 0:
            next_inode = self.get_inode_from_index(inode.next_inode) 
            return self._add_content_to_inode(next_inode, content)

        content_size = len(content)

        size_left_in_current_block = 4096 - inode.last_block_occupy_index

        last_block = inode.get_last_block()

        content_to_append = None
        content_to_new_block = None

        # arquivo estava vazio (nenhum bloco -> nenhum conteúdo anteriormente)
        # todo o novo conteúdo vai para um bloco novo
        if last_block == -1:
            print("no last block, setting content_to_new_block") 
            content_to_new_block = content
        else: 
            print("will append some content to block")
            # Caso o tamanho restante no bloco consiga usar todo o content_size, 
            # Temos apenas content_to_append, sem content_to_new_block
            if size_left_in_current_block >= content_size: 
                content_to_append = content        
            else:
                content_to_append = content[:size_left_in_current_block] if size_left_in_current_block > 0 else None
                content_to_new_block = content[size_left_in_current_block:]
        
        if content_to_append != None:
            self._append_to_block_in_memory(last_block, content_to_append, inode.last_block_occupy_index)
            inode.file_size += len(content_to_append)
            inode.last_block_occupy_index += len(content_to_append)
            self._put_inode_in_memory(inode, False) 
            print("inode last block occupy index", inode.last_block_occupy_index)
            
            test_inode = self.get_inode_from_index(inode.index)
            print("test inode last block occupy index", test_inode.last_block_occupy_index)
             
            
        # Adicionar um novo bloco
        if content_to_new_block != None:
            
            owner_of_block = inode
            # Vamos ter que criar um novo inode para ter o bloco
            if not inode.has_space_for_new_block():
                
                next_inode_new_index = self._get_allocable_space_for_new_inode()
                if next_inode_new_index == -1:
                    return False
                # O novo inode pode ter uma cópia dos metadados do outro, e nunca será 
                # vinculado a um diretório, apenas ao conjunto de inodes que representa 
                # aquele arquivo (apenas o inode original precisa se vincular a um diretório) 
                next_inode = INode(inode.file_name, False, next_inode_new_index, 
                inode.creator, inode.owner, inode.file_size, inode.creation_moment, 
                inode.last_access_moment, inode.access_permissions)
 
                owner_of_block = next_inode
                inode.next_inode = next_inode_new_index
                
                self._put_inode_in_memory(inode, False) 


            block_index = self._get_allocable_space_for_new_block()
            
            if block_index == -1:
                print("Erro: Sem espaço para block")
                return False 
            print("_put_block_in_memory")
            self._put_block_in_memory(block_index, content_to_new_block, True)
            owner_of_block.add_block_index(block_index)
            inode.file_size += len(content_to_new_block)
            owner_of_block.last_block_occupy_index += len(content_to_new_block)
            self._put_inode_in_memory(owner_of_block, owner_of_block != inode)
            
     

        return True

    def create_copy(self, inode, name):

        index = self._get_allocable_space_for_new_inode()

        copied_inode = INode(name, inode.is_dir, 
        index, inode.creator, inode.owner, inode.file_size, 
        inode.creation_moment, inode.last_access_moment, 
        inode.access_permissions, last_block_occupy_index=inode.last_block_occupy_index, 
        blocks=inode.blocks
        ) 

        if inode.next_inode != 0:

            next_inode = self.get_inode_from_index(inode.next_inode)
            copy_next_inode = self.create_copy(next_inode, name) 
            copied_inode.next_inode = copy_next_inode.index
        
        self._put_inode_in_memory(copied_inode, True)
        return copied_inode

    def remove_inode_from_folder(self, inode, parent):
        
        parent.blocks.remove(inode.index)

    
        self._put_inode_in_memory(parent, False)
        
    
    def remove_content_of_inode_from_memory(self, inode):
        with open(self.os_filename, 'r+b') as os_file: 
            
            current_inode = inode

            while current_inode != None:
                self.remove_blocks_from_memory(current_inode, os_file)
                
                inode.blocks = []
                self._put_inode_in_memory(inode, False)
                if inode.next_inode == 0: 
                    current_inode = None
                else:
                    current_inode = self.get_inode_from_index(inode.next_inode)

    def remove_inode_from_memory(self, inode):
        
        with open(self.os_filename, 'r+b') as os_file: 
            
            current_inode = inode

            while current_inode != None:
                print("remove from memory inode", inode.index)
                os_file.seek(inode.index)   
                os_file.write(b'0')

                
                self.remove_blocks_from_memory(current_inode, os_file)
                
                if inode.next_inode == 0:
                    current_inode = None
                else:
                    current_inode = self.get_inode_from_index(inode.next_inode)

    def remove_blocks_from_memory(self, inode, os_file):
        
        for block in inode.blocks:
            
            os_file.seek(self.number_of_inodes_in_memory + block)
            os_file.write(b'0') 
    
    def _get_content_from_block_index(self, block_index):
        
        block_position = self.start_of_block_space + block_index * 4096

        with open(self.os_filename, 'r+b') as os_file: 
            
            os_file.seek(block_position)
            block = os_file.read(4096)
            #block = block.rstrip(b'\x00')
        
        return block

    def get_inode_from_index(self, index): 
        file_position = self.start_of_inode_space + index * self.size_of_inode
        
        with open(self.os_filename, 'rb') as os_file: 
            os_file.seek(file_position)
            
            inode_binary = os_file.read(self.size_of_inode)  
            inode = INode.from_binary(inode_binary, 
            self.number_of_blocks_in_memory, self.number_of_inodes_in_memory)
        
        return inode

    # sets inode in memory (the inode has a .index property that will 
    # be used to know where to set it) 
    def _put_inode_in_memory(self, inode, is_new):

        print("put inode into memory -",inode.file_name)
        print("inode last block occupy index", inode.last_block_occupy_index)

        with open(self.os_filename, 'r+b') as os_file: 

            if is_new:
                os_file.seek(inode.index)
                os_file.write(b'1')

            inode_binary = inode.to_binary(self.number_of_blocks_in_memory, self.number_of_inodes_in_memory)
             
            inode_position =  self.start_of_inode_space + inode.index * self.size_of_inode
            
            os_file.seek(inode_position)
            
            os_file.write(inode_binary)

    '''def test(self, file_path, parent):

        inode = self.get_inode_from_path(file_path, parent)
        print("block ", inode.last_block_occupy_index)
        inode.last_block_occupy_index += 10
        self._put_inode_in_memory(inode, False)
        
        same_inode = self.get_inode_from_path(file_path, parent)
        print("block ", inode.last_block_occupy_index)
    '''

    # Assume que quem chamou a função verificou previamente que o dado 
    # pode ser concatenado no espaço disponível
    def _append_to_block_in_memory(self, block_index, new_data, last_index_used):
        
        
        block_position = self.start_of_block_space + block_index * 4096
        with open(self.os_filename, 'r+b') as os_file: 

            insertion_position = block_position + last_index_used
            os_file.seek(insertion_position)
        
            os_file.write(new_data.encode('utf-8'))

    def _put_block_in_memory(self, block_index, block_data, is_new):

        block_position = self.start_of_block_space + block_index * 4096
        
        with open(self.os_filename, 'r+b') as os_file: 

            if is_new:
                os_file.seek(block_index)
                os_file.write(b'1')
            
            os_file.seek(block_position)
            block_data = block_data.encode('utf-8') + b'\x00' * (4096 - len(block_data))   
            os_file.write(block_data)
            
        
    def _get_allocable_space_for_new_inode(self):
        return self._get_allocable_space_from_range(0, self.number_of_inodes_in_memory)

    def _get_allocable_space_for_new_block(self):
        return self._get_allocable_space_from_range(self.number_of_inodes_in_memory, self.number_of_blocks_in_memory)

    # Retorna indice do primeiro espaço cujo valor seja zero
    # (espaço não usado)
    def _get_allocable_space_from_range(self, start, end, chunk_size=10000):
        with open(self.os_filename, 'rb') as f:
            f.seek(start)  
            current_index = start
            
            # Vai lendo em partes
            while current_index < end:
                remaining_size = end - current_index
                read_size = min(chunk_size, remaining_size)
                chunk = f.read(read_size)

                if not chunk:  # End of file reached
                    break

                for i, byte in enumerate(chunk):
                    if byte == 0:  # Unallocated space found
                        return current_index + i

                current_index += len(chunk)

        return -1   