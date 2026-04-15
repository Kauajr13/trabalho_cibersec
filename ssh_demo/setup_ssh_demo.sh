#!/bin/bash

usuario="victima"
senha="senha123"

echo "Criando usuário de demonstração SSH: $usuario"

sudo useradd -m -s /bin/bash "$usuario" 2>/dev/null

sudo systemctl is-active --quiet ssh || {
    sudo systemctl start ssh
}

echo "Lab pronto"
echo "localhost (127.0.0.1)"
echo "Porta   : 22"
echo "Usuário : $usuario"
echo "Senha   : $senha"
