# nlp_processor.py
import re

class NLPProcessor:
    def is_natural_language(self, text):
        # Check if text contains natural language indicators
        nl_indicators = [
            'create', 'make', 'new', 'list', 'show', 'display', 
            'move', 'copy', 'delete', 'remove', 'change'
        ]
        
        text_lower = text.lower()
        has_nl_indicator = any(word in text_lower for word in nl_indicators)
        has_command = any(cmd in text_lower for cmd in ['ls', 'cd', 'mkdir', 'rm', 'cp', 'mv', 'cat'])
        
        return has_nl_indicator and not has_command
    
    def process(self, text):
        text = text.lower()
        commands = []
        
        # Create directory
        if re.search(r'(create|make).*(directory|folder)', text):
            match = re.search(r'(?:called|named|with name)\s+([\w\-\.]+)', text)
            if match:
                dir_name = match.group(1)
                commands.append(f"mkdir {dir_name}")
            else:
                commands.append("echo 'Please specify a directory name'")
        
        # List files
        elif re.search(r'(list|show|display).*(files|documents|content)', text):
            match = re.search(r'in\s+([\w\-\.\/]+)', text)
            if match:
                path = match.group(1)
                commands.append(f"ls {path}")
            else:
                commands.append("ls")
        
        # Current directory
        elif re.search(r'(current|present).*(directory|folder)', text):
            commands.append("pwd")
        
        # Move file
        elif re.search(r'move.*file', text):
            file_match = re.search(r'move\s+([\w\-\.]+)', text)
            dir_match = re.search(r'(?:to|into)\s+([\w\-\.]+)', text)
            if file_match and dir_match:
                file_name = file_match.group(1)
                dir_name = dir_match.group(1)
                commands.append(f"mv {file_name} {dir_name}")
            else:
                commands.append("echo 'Please specify both file and destination'")
        
        # Copy file
        elif re.search(r'copy.*file', text):
            file_match = re.search(r'copy\s+([\w\-\.]+)', text)
            dir_match = re.search(r'(?:to|into)\s+([\w\-\.]+)', text)
            if file_match and dir_match:
                file_name = file_match.group(1)
                dir_name = dir_match.group(1)
                commands.append(f"cp {file_name} {dir_name}")
            else:
                commands.append("echo 'Please specify both file and destination'")
        
        # Delete file
        elif re.search(r'(delete|remove).*file', text):
            match = re.search(r'(delete|remove)\s+([\w\-\.]+)', text)
            if match:
                file_name = match.group(2)
                commands.append(f"rm {file_name}")
            else:
                commands.append("echo 'Please specify a file to delete'")
        
        # Change directory
        elif re.search(r'change.*(directory|folder)', text):
            match = re.search(r'to\s+([\w\-\.\/]+)', text)
            if match:
                dir_name = match.group(1)
                commands.append(f"cd {dir_name}")
            else:
                commands.append("echo 'Please specify a directory'")
        
        # Show file content
        elif re.search(r'show.*content', text):
            match = re.search(r'of\s+([\w\-\.]+)', text)
            if match:
                file_name = match.group(1)
                commands.append(f"cat {file_name}")
            else:
                commands.append("echo 'Please specify a file'")
        
        # System info
        elif re.search(r'system.*info', text):
            commands.append("system-info")
        
        # If no pattern matched
        else:
            commands.append(f"echo 'I didn't understand: {text}'")
        
        return commands