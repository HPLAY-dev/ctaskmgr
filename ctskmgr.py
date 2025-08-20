import ctypes
import signal
import psutil
import os


def openfile(file_path):
    file_path = os.path.abspath(file_path)
    print(file_path)
    ctypes.windll.shell32.ShellExecuteW(None, "open", "explorer.exe", f'/select,{file_path}', None, 1)

def safekill(item):
    '''kill item as PID or Executable File Name'''
    if type(tiem) == int or item.isdigit():
        os.system('taskkill /F /PID ' + str(item))
    else:
        os.system('taskkill /F /IM ' + item)

def get_procs_info():
    pids = psutil.pids()
    result = {}
    for pid in pids:
        proc = psutil.Process(pid)
        current = {}
        current['name'] = proc.name()
        try:
            current['exe'] = proc.exe()
            current['cmd'] = proc.cmdline()
            current['stat'] = proc.status() # https://psutil.readthedocs.io/en/latest/#psutil.Process.status
            current['cpu'] = str(proc.cpu_percent() / psutil.cpu_count())+'%' # winlike, 200%(50% each, 4 cores) => 50%
            current['mem'] = int(proc.memory_info().rss/1024)*1024
        except psutil.AccessDenied:
            current['exe'] = ''
            current['cmd'] = ''
            current['stat'] = ''
            current['cpu'] = 0
            current['mem'] = 0
        result[pid] = current
    return result

def set_affinity(pid: int, affinity: list or str) -> None:
    if affinity == 'max':
        affinity = []
    if max(affinity) <= psutil.cpu_count():
        psutil.Process(pid).cpu_affinity(affinity)
    else:
        raise IndexError("the max value in affinity > cpu_count")

def print_full():
    procs_info = get_procs_info()
    length = {
        'name': [],
        'exe': [],
        # 'cmd': [],
        # 'stat': [],
        'cpu': [],
        'mem': []
    }
    for pid in procs_info:
        proc = procs_info[pid]
        length['exe'].append(len(proc['exe'].split('\\')[-1])+1)
        length['name'].append(len(proc['name'])+1)
        # length['cmd'].append(len(proc['cmd'])+1)
        # length['stat'].append(len(proc['stat'])+1)
        cpu = str(proc['cpu'])
        length['cpu'].append(len(cpu)+1)
        if proc['mem'] < 1048577:
            mem = str(proc['mem'] / 1024) + 'KB'
        else:
            mem = str(proc['mem'] / 1024 / 1024) + 'MB'
        length['mem'].append(len(mem)+1)
    for item in length:
        length[item] = max(length[item])

    print(f"PID   ProcName{(length['name']-8)*' '}CPU{(length['cpu']-3)*' '}Mem{(length['mem']-3)*' '}")
    line = 1
    for pid in procs_info:
        line += 1

        proc = procs_info[pid]

        pid_str = str(pid)
        pid_str = pid_str+' '*(6-len(pid_str))

        name_str = proc['name']
        name_str = name_str + (length['name']-len(name_str))*' '

        exe_str = proc['exe'].split('\\')[-1]
        exe_str = exe_str + (length['exe']-len(exe_str))*' '

        cpu_str = str(proc['cpu'])
        cpu_str = cpu_str + (length['cpu']-len(cpu_str))*' '

        if proc['mem'] < 1048577:
            mem_str = str(proc['mem'] / 1024) + 'KB'
        else:
            mem_str = str(proc['mem'] / 1024 / 1024) + 'MB'
        mem_str = mem_str + (length['mem']-len(mem_str))*' '
        
        if line > cons_h-1:
            line = 0
            sub_cmd = input('Press ENTER to continue, "exit" to stop')
            if sub_cmd.lower() == 'exit':
                return 7
        print(pid_str+name_str+cpu_str+mem_str)

stop = False
cons_w = os.get_terminal_size().columns
cons_h = os.get_terminal_size().lines

print('Console Taskmgr  '+str(cons_w)+'x'+str(cons_h))
print('Type "help" for a list of available commands')

while not stop:
    pids = psutil.pids()
    cmd = input('> ').lower().split(' ')


    if cmd[0] == 'help':
        print('ConsoleTaskmgr Help')
        print('affinity <pid> 0 1 2 3...')
        print('  Set the CPU affinity of a process.')
        print('chkpid <pid>')
        print('  Print the detailed infomation of the process.')
        print('getpid <*.exe>')
        print('  Print the PID of the Executable File(if exist).')
        print('kill <pid1> <pid2> ...')
        print('  Kill the process.')
        print('killexe <1.exe> <2.exe> ...')
        print('  Kill the process tree of the Executable File.')
        print('list all')
        print('  Print a list of detailed processes.')
        print('list pid')
        print('  Print a list of PID exists.')
        print('openpid <pid>')
        print('  Open an Explorer.EXE window with the Executable File of the process selected.')
        print('os <command> ...')
        print('  Execute a command via system terminal.')

    elif cmd[0] == 'list' or cmd[0] == 'l':
        if len(cmd) == 1:
            print('usage: list <pid; full>')
            continue
        if cmd[1] == 'pid' or cmd[1] == 'pids' or cmd[1] == 'p':
            string = ''
            current_x = 0
            for pid in pids:
                current_x += 6
                if current_x >= cons_w-4:
                    string = string+'\n'
                    current_x = 0
                string = string+str(pid)+(6-len(str(pid)))*' '
            print(string)
        if cmd[1] == 'all' or cmd[1] == 'a':
            print_full()

    elif cmd[0] == 'kill' or cmd[0] == 'k':
        if len(cmd) == 1:
            print('usage: kill <pid>')
            continue
        else:
            for pid in cmd[1:]:
                try:
                    safekill(int(pid))
                except:
                    print("Error")

    elif cmd[0] == 'affinity' or cmd[0] == 'a':
        if len(cmd) == 1 and not cmd[1].isdigit():
            print('usage: affinity <PID> 0 1 2 3 ...')
            continue
        try:
            cores = cmd[2:]
            for i in range(len(cores)):
                cores[i] = int(cores[i])
            set_affinity(cmd[1], cores)
        except IndexError:
            print('The max value in affinity > cpu_count')

    elif cmd[0] == 'getpid' or cmd[0] == 'g':
        if len(cmd) == 1:
            print('usage: getpid <*.exe>')
            continue
        pids = psutil.pids()
        for pid in pids:
            proc = psutil.Process(pid)
            try:
                exe = proc.exe().split('\\')[-1]
            except:
                continue
            if exe == cmd[1]:
                print(pid, end=' ')
                continue
            elif exe == cmd[1]+'.exe':
                print(pid, end=' ')
                continue
        print()

    elif cmd[0] == 'openpid' or cmd[0] == 'o':
        if len(cmd) == 1 or not cmd[1].isdigit() or not int(cmd[1]) in psutil.pids():
            print('usage: openpid <PID>')
            continue
        proc = psutil.Process(int(cmd[1]))
        openfile(proc.exe())

    elif cmd[0] == 'chkpid' or cmd[0] == 'c':
        length = {
            'name': [],
            'exe': [],
            # 'cmd': [],
            # 'stat': [],
            'cpu': [],
            'mem': []
        }
        if len(cmd) == 1 or not cmd[1].isdigit() or not int(cmd[1]) in psutil.pids():
            print('usage: chkpid <PID>')
            continue
        proc = psutil.Process(int(cmd[1]))
        if int(cmd[1]) == 0:
            print('Name       System')
            print('Executable C:\\Windows\\System32\\ntoskrnl.exe')
        elif int(cmd[1]) == 140:
            print('Name       Secure System')
            print('Executable C:\\Windows\\System32\\ntoskrnl.exe')
        try:
            print('Executable '+proc.exe())
            cmdl = proc.cmdline()
            if len(' '.join(cmdl)) > cons_w:
                print('Cmd. Line  ')
                for i in cmdl:
                    print('           '+i.replace('\n', ''))
            else:
                print('Cmd. Line  '+' '.join(cmdl))
            print('CPU Usage  '+str(int(proc.cpu_percent()/1024/1024))+'%')
            print('Memory     '+str(int(proc.memory_info().rss/1024))+'KB')
        except psutil.AccessDenied:
            pass

    elif cmd[0] == 'killexe' or cmd[0] == 'ke':
        if len(cmd) == 1:
            print('usage: killexe <*.exe> <*.exe> ...')
            continue
        for i in cmd[1:]:
            safekill(i)
    
    elif cmd[0] == 'os':
        if len(cmd) == 1:
            print('usage: os <command>')
            continue
        os.system(' '.join(cmd[1:]))
    
    elif cmd[0] == 'exit' or cmd[0] == 'x':
        stop = True
    
    elif not cmd[0].strip():
        continue

    else:
        print('Unknown command')