# Ambiente experimental

Registro das versões usadas, para que o experimento possa ser reproduzido.

## Máquina hospedeira

| Item | Versão |
|---|---|
| Sistema | Zorin OS 18.1 |
| Kernel | 7.0.0-44-generic |
| Virtualização | KVM |
| QEMU | 8.2.2 |
| libvirt | 10.0.0 |
| virt-manager | 4.1.0 |

## Máquina virtual

| Item | Valor |
|---|---|
| Nome | vm-ransomware |
| Sistema | Ubuntu Server 26.04.1 LTS (ISO `ubuntu-26.04.1-live-server-amd64.iso`) |
| Kernel | 7.0.0-48-generic |
| Python | 3.14.4 |
| Memória | 4 GB |
| CPUs | 2 |
| Disco | 25 GB (qcow2), raiz ext4 sobre LVM com 11,5 GB |
| Perfil de SO no virt-manager | Ubuntu 25.10 (a base do virt-manager ainda não lista o 26.04; afeta só o hardware virtual sugerido) |
| Pacotes extras na instalação | nenhum (sem OpenSSH, sem snaps) |
| Bibliotecas Python | [preencher após instalar: watchdog, cryptography] |

## Isolamento

- [ ] Placa de rede removida da VM
- [ ] Snapshot do estado limpo criado: [preencher nome]

A rede (NAT do libvirt) ficou ativa apenas durante a instalação do sistema e dos pacotes. Depois disso, a placa de rede é removida e o snapshot é tirado, e todos os experimentos partem desse snapshot.
