document.addEventListener('DOMContentLoaded', function() {
    const terminalOutput = document.getElementById('terminal-output');
    const commandInput = document.getElementById('command-input');
    const currentDirElement = document.getElementById('current-dir');
    const systemInfoDisplay = document.getElementById('system-info-display');
    const refreshSystemInfoBtn = document.getElementById('refresh-system-info');
    
    let commandHistory = [];
    let historyIndex = -1;
    
    // Focus on input field
    commandInput.focus();
    
    // Load system info
    loadSystemInfo();
    
    // Event listeners
    commandInput.addEventListener('keydown', handleInput);
    refreshSystemInfoBtn.addEventListener('click', loadSystemInfo);
    
    function handleInput(e) {
        if (e.key === 'Enter') {
            const command = commandInput.value.trim();
            if (command) {
                executeCommand(command);
                commandInput.value = '';
                commandHistory.push(command);
                historyIndex = commandHistory.length;
            }
        } else if (e.key === 'ArrowUp') {
            e.preventDefault();
            if (commandHistory.length > 0) {
                if (historyIndex > 0) {
                    historyIndex--;
                }
                commandInput.value = commandHistory[historyIndex] || '';
            }
        } else if (e.key === 'ArrowDown') {
            e.preventDefault();
            if (historyIndex < commandHistory.length - 1) {
                historyIndex++;
                commandInput.value = commandHistory[historyIndex] || '';
            } else {
                historyIndex = commandHistory.length;
                commandInput.value = '';
            }
        } else if (e.key === 'Tab') {
            e.preventDefault();
            // TODO: Implement tab completion
        }
    }
    
    function executeCommand(command) {
        // Display the command
        addOutput(`$ ${command}`, 'command');
        
        // Send to server
        fetch('/execute', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ command: command })
        })
        .then(response => response.json())
        .then(data => {
            if (data.output) {
                // Check if output contains error messages
                if (data.output.includes('Error:') || data.output.includes('cannot') || data.output.includes('not found')) {
                    addOutput(data.output, 'error');
                } else {
                    addOutput(data.output, 'output');
                }
            }
            currentDirElement.textContent = data.current_dir;
        })
        .catch(error => {
            addOutput(`Error: ${error}`, 'error');
        });
    }
    
    function addOutput(text, type = 'output') {
        const outputElement = document.createElement('div');
        outputElement.className = `command-output ${type}`;
        
        if (type === 'command') {
            outputElement.innerHTML = `<span class="command-line">${text}</span>`;
        } else {
            outputElement.textContent = text;
        }
        
        terminalOutput.appendChild(outputElement);
        terminalOutput.scrollTop = terminalOutput.scrollHeight;
    }
    
    function loadSystemInfo() {
        systemInfoDisplay.innerHTML = 'Loading system info...';
        fetch('/system-info')
            .then(response => response.json())
            .then(data => {
                displaySystemInfo(data);
            })
            .catch(error => {
                systemInfoDisplay.textContent = 'Error loading system info';
            });
    }
    
    function displaySystemInfo(info) {
        let html = `
            <div><strong>CPU:</strong> ${info.cpu.percent}% (${info.cpu.count} cores)</div>
            <div><strong>Memory:</strong> ${info.memory.percent}% (${info.memory.used}GB/${info.memory.total}GB)</div>
            <div><strong>Disk:</strong> ${info.disk.percent}% (${info.disk.used}GB/${info.disk.total}GB)</div>
            <div><strong>Boot Time:</strong> ${info.boot_time}</div>
        `;
        systemInfoDisplay.innerHTML = html;
    }
    
    // Add initial help text
    addOutput('Type "help" for available commands or use natural language queries like "create a folder called test"', 'info');
});