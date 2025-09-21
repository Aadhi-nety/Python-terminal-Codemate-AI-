import os
import subprocess
import shutil
import json
from system_monitor import SystemMonitor
from nlp_processor import NLPProcessor

class TerminalBackend:
    def __init__(self):
        self.current_dir = os.getcwd()
        self.system_monitor = SystemMonitor()
        self.nlp_processor = NLPProcessor()
        self.command_history = []
        
    def execute(self, command):
        # Add to command history
        self.command_history.append(command)
        
        # Check for special commands
        if command.lower() in ['exit', 'quit']:
            return "Goodbye! This terminal session will remain active.", self.current_dir
            
        # Check if it's a natural language command
        if self.nlp_processor.is_natural_language(command):
            return self.process_natural_language(command)
            
        # Process standard commands
        return self.process_command(command)
    
    def process_command(self, command):
        parts = command.split()
        if not parts:
            return "", self.current_dir
            
        cmd = parts[0]
        args = parts[1:]
        
        try:
            if cmd == 'cd':
                if not args:
                    # Go to home directory
                    new_dir = os.path.expanduser("~")
                else:
                    new_dir = os.path.join(self.current_dir, args[0]) if not os.path.isabs(args[0]) else args[0]
                
                if os.path.exists(new_dir) and os.path.isdir(new_dir):
                    os.chdir(new_dir)
                    self.current_dir = os.getcwd()
                    return "", self.current_dir
                else:
                    return f"cd: {args[0]}: No such file or directory", self.current_dir
                    
            elif cmd == 'pwd':
                return self.current_dir, self.current_dir
                
            elif cmd == 'ls':
                path = self.current_dir if not args else args[0]
                if not os.path.isabs(path):
                    path = os.path.join(self.current_dir, path)
                
                if not os.path.exists(path):
                    return f"ls: cannot access '{path}': No such file or directory", self.current_dir
                
                try:
                    items = os.listdir(path)
                    output = []
                    for item in items:
                        full_path = os.path.join(path, item)
                        if os.path.isdir(full_path):
                            output.append(f"{item}/")
                        elif os.access(full_path, os.X_OK):
                            output.append(f"{item}*")
                        else:
                            output.append(item)
                    return "\n".join(output), self.current_dir
                except PermissionError:
                    return f"ls: cannot open directory '{path}': Permission denied", self.current_dir
                
            elif cmd == 'mkdir':
                if not args:
                    return "mkdir: missing operand", self.current_dir
                
                for dir_name in args:
                    try:
                        os.makedirs(os.path.join(self.current_dir, dir_name), exist_ok=True)
                    except Exception as e:
                        return f"mkdir: cannot create directory '{dir_name}': {e}", self.current_dir
                return "", self.current_dir
                
            elif cmd == 'rm':
                if not args:
                    return "rm: missing operand", self.current_dir
                
                output = []
                for item in args:
                    try:
                        item_path = os.path.join(self.current_dir, item)
                        if os.path.isdir(item_path):
                            shutil.rmtree(item_path)
                        else:
                            os.remove(item_path)
                    except Exception as e:
                        output.append(f"rm: cannot remove '{item}': {e}")
                return "\n".join(output), self.current_dir
                
            elif cmd == 'cp':
                if len(args) < 2:
                    return "cp: missing file operand", self.current_dir
                
                source = os.path.join(self.current_dir, args[0]) if not os.path.isabs(args[0]) else args[0]
                dest = os.path.join(self.current_dir, args[1]) if not os.path.isabs(args[1]) else args[1]
                
                if not os.path.exists(source):
                    return f"cp: cannot stat '{args[0]}': No such file or directory", self.current_dir
                
                try:
                    if os.path.isdir(source):
                        shutil.copytree(source, dest)
                    else:
                        shutil.copy2(source, dest)
                except Exception as e:
                    return f"cp: cannot copy '{args[0]}' to '{args[1]}': {e}", self.current_dir
                return "", self.current_dir
                
            elif cmd == 'mv':
                if len(args) < 2:
                    return "mv: missing file operand", self.current_dir
                
                source = os.path.join(self.current_dir, args[0]) if not os.path.isabs(args[0]) else args[0]
                dest = os.path.join(self.current_dir, args[1]) if not os.path.isabs(args[1]) else args[1]
                
                if not os.path.exists(source):
                    return f"mv: cannot stat '{args[0]}': No such file or directory", self.current_dir
                
                try:
                    shutil.move(source, dest)
                except Exception as e:
                    return f"mv: cannot move '{args[0]}' to '{args[1]}': {e}", self.current_dir
                return "", self.current_dir
                
            elif cmd == 'cat':
                if not args:
                    return "cat: missing file operand", self.current_dir
                
                output = []
                for file_name in args:
                    try:
                        file_path = os.path.join(self.current_dir, file_name) if not os.path.isabs(file_name) else file_name
                        with open(file_path, 'r') as f:
                            output.append(f.read())
                    except Exception as e:
                        output.append(f"cat: {file_name}: {e}")
                return "\n".join(output), self.current_dir
                
            elif cmd == 'echo':
                return " ".join(args), self.current_dir
                
            elif cmd == 'clear':
                return "\033[2J\033[H", self.current_dir
                
            elif cmd == 'history':
                return "\n".join([f"{i+1}  {cmd}" for i, cmd in enumerate(self.command_history)]), self.current_dir
                
            elif cmd == 'system-info':
                info = self.get_system_info()
                return json.dumps(info, indent=2), self.current_dir
                
            elif cmd == 'help':
                return self.show_help(), self.current_dir
                
            else:
                # For unknown commands, return help instead of executing system commands
                return f"{cmd}: command not found. Type 'help' for available commands.", self.current_dir
                    
        except Exception as e:
            return f"Error executing command: {e}", self.current_dir
    
    def process_natural_language(self, text):
        commands = self.nlp_processor.process(text)
        output = []
        
        for cmd in commands:
            result, self.current_dir = self.process_command(cmd)
            output.append(f"Executing: {cmd}\n{result}")
            
        return "\n\n".join(output), self.current_dir
    
    def get_system_info(self):
        return self.system_monitor.get_info()
    
    def get_current_dir(self):
        return self.current_dir
    
    def show_help(self):
        help_text = """
Available Commands:

File Operations:
  ls [path]        - List directory contents
  cd [directory]   - Change directory
  pwd              - Print working directory
  mkdir <dir>      - Create a directory
  rm <file/dir>    - Remove a file or directory
  cp <src> <dest>  - Copy files or directories
  mv <src> <dest>  - Move or rename files or directories
  cat <file>       - Display file contents

System Information:
  system-info      - Show system information (CPU, memory, disk)
  history          - Show command history

Other:
  clear            - Clear the terminal screen
  help             - Show this help message

Natural Language Examples:
  "create a folder called test"
  "list files in documents"
  "show system info"
  "delete the file example.txt"
"""
        return help_text