import socket
import threading
import IlyasMessageProtocol
from sys import argv as ar

if len(ar) == 1:
    SERVER_PORT = 8652
    SERVER_HOST = '127.0.0.1'
else:
    SERVER_PORT = 8652
    SERVER_HOST = '62.60.178.229'

socket_client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

socket_client.connect((SERVER_HOST, SERVER_PORT))

lock = threading.Lock()

print('connected')
logged_status = None

attempts = 3

while attempts != 0:
    name = input('Enter your name:')
    password = input('Enter your password:')
    IlyasMessageProtocol.send(socket_client, name.encode(), 'TXT', 'a')
    IlyasMessageProtocol.send(socket_client, password.encode(), 'TXT')
    password_status = IlyasMessageProtocol.receive(socket_client)[1]
    if int(password_status) == 1:
        logged_status = 1
        break
    if int(password_status) == 2:
        attempts -= 1
        print('Try again')

if attempts == 0:
    raise ConnectionError('Authentication failed')
else:
    print('You are logged in')

full_message = IlyasMessageProtocol.receive(socket_client)[1]
print(full_message)

exit_condition = True


def make_list_of_users(output: list):
    return_text = ''
    for user in output:
        return_text += f'{user['Users.username']}: '
        return_text += user['status']
        if user['Users.username'] == name:
            return_text += ' (you)'
        return_text += f'\n'

    return return_text


def change_password():
    old_password = input('Enter old password:')
    IlyasMessageProtocol.send(socket_client, old_password.encode(), 'TXT')
    checked_old_password_status = IlyasMessageProtocol.receive(socket_client)[1]
    print(checked_old_password_status)
    if checked_old_password_status == 1:
        new_password = input('Enter new password:')
        IlyasMessageProtocol.send(socket_client, new_password.encode(), 'TXT')
    else:
        print('error')


def send_message():
    global exit_condition
    while exit_condition:
        a = input('')
        print(a)
        if a == '/change_password':
            print('this part is working')
            lock.acquire()
            IlyasMessageProtocol.send(socket_client, a.encode(), 'TXT')
            change_password()
            lock.release()
        elif a != 'exit':
            IlyasMessageProtocol.send(socket_client, a.encode(), 'TXT')
        else:
            IlyasMessageProtocol.send(socket_client, '200'.encode(), 'ERR')
            exit_condition = False


def get_message():
    global exit_condition
    while exit_condition:
        string_and_type = IlyasMessageProtocol.receive(socket_client)
        print(string_and_type)
        if string_and_type[1] == 200:
            exit_condition = False
        elif string_and_type[0] == 'JSN':
            print(make_list_of_users(string_and_type[1]))
        else:
            print(string_and_type[1])


thread_send_m = threading.Thread(target=send_message)
thread_get_m = threading.Thread(target=get_message)

thread_send_m.start()
# thread_get_m.start()
# thread_get_m.join()
thread_send_m.join()
socket_client.close()
