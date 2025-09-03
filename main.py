
import os # Usado apenas para criar o os.txt
import struct
from storage_manager import StorageManager
from file_manager import FileManager


storage_manager = StorageManager()


storage_manager.create_os_file()

file_manager = FileManager(storage_manager)
file_manager.start()

while True:

    file_manager.print_current_tree()
    user_input = input()

    command = user_input.split(" ")

    try:
        if command[0] == "cd":
            folder_to_go = command[1] if len(command) > 1 else ""
            if folder_to_go == ".":
                continue
            file_manager.cd_directory(folder_to_go)

        if command[0] == "mv":
            
            file_path = command[1] 
            new_file_path = command[2]
            file_manager.move_file(command[1], command[2])

        if command[0] == "cp":
            file_path = command[1] 
            new_file_path = command[2]
            file_manager.move_file(command[1], command[2], remove_origin=False)

        if command[0] == "ln":
            pass 

        if command[0] == "rmdir": 
            file_path = command[1] if len(command) > 1 else ""
            file_manager.remove_file(file_path, dir_only=True) 

        if command[0] == "ls":
            
            dir = command[1] if len(command) > 1 else ""
            file_manager.list_directory(dir)
            
        if command[0] == "echo":
            
            if ">" in command:
                to_file = command[command.index(">") + 1]
                content = user_input[5:user_input.index(">")]
                
                end_index_of_file_name = user_input.index(to_file) + len(to_file)
                #print(end_index_of_file_name, len(user_input))
                if len(user_input) > end_index_of_file_name: 
                    content += (user_input[end_index_of_file_name+1:])
                print(to_file, content)
                file_manager.create_file_with_content(to_file, content)
            elif ">>" in command:
                to_file = command[command.index(">>") + 1]

                content = user_input[5:user_input.index(">")]
                
                end_index_of_file_name = user_input.index(to_file) + len(to_file)
                #print(end_index_of_file_name, len(user_input))
                if len(user_input) > end_index_of_file_name: 
                    content += (user_input[end_index_of_file_name+1:])
                file_manager.append_content_to_file_or_create(to_file, content)
            else:
                print(user_input[5:]) 
            

        if command[0] == "cat":

            # todo : implement behaviour when cat receives no additional arguments
            arq = command[1] if len(command) > 1 else ""
            file_manager.print_file_content(arq)  

        if command[0] == "touch":

            file_path = command[1] if len(command) > 1 else ""
            
            file_manager.create_file(file_path, False)

        if command[0] == "rm":
            file_path = command[1] if len(command) > 1 else ""
            file_manager.remove_file(file_path) 

        if command[0] == "mkdir":
            file_path = command[1] if len(command) > 1 else ""
            file_manager.create_file(file_path, True)

        #if command[0] == "test":
        #    file_path = [command[1]]
        #    storage_manager.test(file_path, file_manager.root)
        
    except Exception as e:
        print(e)        
