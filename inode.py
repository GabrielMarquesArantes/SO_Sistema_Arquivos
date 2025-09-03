import struct
import json
import math



def calculate_pointer_size(number_of_blocks):
    # Calculate the number of bits required to address the blocks
    pointer_size_bits = math.ceil(math.log2(number_of_blocks))

    # Convert to bytes (since a pointer is typically a whole number of bytes)
    pointer_size_bytes = math.ceil(pointer_size_bits / 8)

    return pointer_size_bits


blocks_per_inode = 16

class INode:
     
    def __init__(self, file_name, is_dir, index, creator, owner, file_size, creation_moment, last_access_moment, access_permissions,
    last_block_occupy_index=0,
    next_inode=0, blocks=None):
        self.file_name = file_name
        self.is_dir = is_dir  # Tell if inode is directory or file
        self.index = index  # Where it is in the file
        self.creator = creator
        self.owner = owner
        self.file_size = file_size
        self.creation_moment = creation_moment
        self.last_access_moment = last_access_moment
        self.access_permissions = access_permissions  # List
        self.next_inode = next_inode
        self.blocks = blocks if blocks is not None else []  # If no blocks are provided, create an empty list
        self.last_block_occupy_index = last_block_occupy_index

    def add_block_index(self, index):
        self.blocks.append(index)
     
    def has_space_for_new_block(self):
        return len(self.blocks) < blocks_per_inode
    def get_last_block(self):
        if len(self.blocks) == 0:
            return -1
        return self.blocks[-1]
    def to_binary(self, number_of_blocks_in_memory, number_of_inodes_in_memory):
        # Convert attributes to binary format.
        
        inodes_space = calculate_pointer_size(number_of_inodes_in_memory)

        
        file_name_bytes = self.file_name.encode('utf-8')
        file_name_padded = file_name_bytes + b'\x00' * (255 - len(file_name_bytes))  # Pad to 255 bytes
        
        is_dir_binary = b'\x01' if self.is_dir else b'\x00'

        index_binary = self.index.to_bytes(inodes_space, byteorder='big')
        index_padded = index_binary#index_binary + b'\x00' * (inodes_space - len(index_binary)) 

        creator_bytes = self.creator.encode('utf-8')
        creator_padded = creator_bytes + b'\x00' * (255 - len(creator_bytes))  # Pad to 255 bytes
        
        owner_bytes = self.owner.encode('utf-8')
        owner_padded = owner_bytes + b'\x00' * (255 - len(owner_bytes))  # Pad to 255 bytes
        
        file_size_binary = self.file_size.to_bytes(31, byteorder='big')# struct.pack('Q', self.file_size)  
        file_size_padded = file_size_binary# file_size_binary + b'\x00' * (31 - len(file_size_binary))
        
        # Convert to milliseconds and pack into 64 bits
        creation_binary = self.creation_moment.to_bytes(255, byteorder='big') #struct.pack('Q', int(self.creation_moment))  
        creation_padded = creation_binary# creation_binary + b'\x00' * (255 - len(creation_binary))
        last_access_binary = self.last_access_moment.to_bytes(255, byteorder='big')# struct.pack('Q', int(self.last_access_moment))  # 8 bytes for last access time in ms
        last_access_padded = last_access_binary# last_access_binary + b'\x00' * (255 - len(last_access_binary))
 
        last_block_occupy_index_binary = (self.last_block_occupy_index).to_bytes(calculate_pointer_size(4096), byteorder='big')# struct.pack('Q', self.last_block_occupy_index)
        last_block_occupy_index_padded = last_block_occupy_index_binary#last_block_occupy_index_binary + b'\x00' * (calculate_pointer_size(4096) - len(last_block_occupy_index_binary))
        #print("last_block_occupy_index_binary:",last_block_occupy_index_binary, "from", self.last_block_occupy_index) 
        #print("Last byte (int):", last_block_occupy_index_binary[-1])

        next_inode_binary = self.next_inode.to_bytes(inodes_space, byteorder='big')# struct.pack('Q', self.next_inode)
        next_inode_padded = next_inode_binary#next_inode_binary + b'\x00' * (inodes_space - len(next_inode_binary))
        #permissions_binary = json.dumps(self.access_permissions).encode('utf-8')  # Convert permissions to JSON
        #permissions_padded = permissions_binary + b'\x00' * (512 - len(permissions_binary))  # Pad to 512 bytes
        blocks_binary = json.dumps(self.blocks).encode('utf-8')  # Convert blocks to JSON
        blocks_space = calculate_pointer_size(number_of_blocks_in_memory) * blocks_per_inode
        blocks_padded = blocks_binary + b'\x00' * (blocks_space - len(blocks_binary))  # Pad to 1024 bytes
        
        '''print(f"file_name: {len(file_name_padded)} bits, "
          f"is_dir: {len(is_dir_binary)} bits, "
          f"index: {len(index_padded)} bits, "
          f"creator: {len(creator_padded)} bits, "
          f"owner: {len(owner_padded)} bits, "
          f"file_size: {len(file_size_padded)} bits, "
          f"creation_moment: {len(creation_padded)} bits, "
          f"last_access_moment: {len(last_access_padded)} bits, "
          f"last_block_occupy_index: {len(last_block_occupy_index_padded)} bits, "
          f"next_inode: {len(next_inode_padded)} bits, "
          f"blocks: {len(blocks_padded)} bits")'''
        # Concatenate all binary data
        return (
            file_name_padded +
            is_dir_binary +
            index_padded +
            creator_padded +
            owner_padded +
            file_size_padded +
            creation_padded +
            last_access_padded +
            next_inode_padded + 
            last_block_occupy_index_padded +
            #permissions_padded +
            blocks_padded
        )
        
    @classmethod
    def from_binary(cls, binary_data, number_of_blocks_in_memory, number_of_inodes_in_memory):
        offset = 0

        # Decode file name
        file_name = binary_data[offset:offset + 255].rstrip(b'\x00').decode('utf-8')
        offset += 255

        # Decode is_dir
        is_dir = binary_data[offset] == 1
        offset += 1

        # Decode index
        inodes_space = calculate_pointer_size(number_of_inodes_in_memory)
        index = int.from_bytes(binary_data[offset:offset + inodes_space], byteorder='big')#struct.unpack('I', binary_data[offset:offset + inodes_space])[0]
        offset += inodes_space
 
        # Decode creator
        creator = binary_data[offset:offset + 255].rstrip(b'\x00').decode('utf-8')
        offset += 255

        # Decode owner
        owner = binary_data[offset:offset + 255].rstrip(b'\x00').decode('utf-8')
        offset += 255

        # Decode file size
        file_size = int.from_bytes(binary_data[offset:offset + 31], byteorder='big')# struct.unpack('Q', binary_data[offset:offset + 8])[0]
        offset += 31  # Move past padded size

        # Decode creation moment
        creation_moment = int.from_bytes(binary_data[offset:offset + 255], byteorder='big')#struct.unpack('Q', binary_data[offset:offset + 8])[0]
        offset += 255  # Move past padded size

        # Decode last access moment
        last_access_moment = int.from_bytes(binary_data[offset:offset + 255], byteorder='big')#struct.unpack('Q', binary_data[offset:offset + 8])[0]
        offset += 255  # Move past padded size

        # Decode last block occupy index
        last_block_occupy_index_space = calculate_pointer_size(4096)

        # Decode next inode
        next_inode = int.from_bytes(binary_data[offset:offset + inodes_space], byteorder='big')#struct.unpack('Q', binary_data[offset:offset + inodes_space])[0]
        offset += inodes_space
        
        #padded_binary_string = binary_string.zfill((len(binary_string) + 7) // 8 * 8)

        #print(f'value of last block occupy binary, {binary_data[offset:offset + last_block_occupy_index_space]}')
        last_block_value = binary_data[offset:offset + last_block_occupy_index_space]
        last_block_occupy_index = int.from_bytes(last_block_value, byteorder="big")
        offset += last_block_occupy_index_space   
 

        # Decode blocks
        blocks_space = calculate_pointer_size(number_of_blocks_in_memory) * blocks_per_inode
        blocks_binary = binary_data[offset:offset + blocks_space].rstrip(b'\x00')
        blocks = json.loads(blocks_binary.decode('utf-8'))

        # Return an instance of INode
        return cls(
            file_name=file_name,
            is_dir=is_dir,
            index=index,
            creator=creator,
            owner=owner,
            file_size=file_size, 
            creation_moment=creation_moment,
            last_access_moment=last_access_moment,
            last_block_occupy_index=last_block_occupy_index, 
            next_inode=next_inode,
            access_permissions=[],  # Default or redefined later
            blocks=blocks
        )
