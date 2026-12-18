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
| Fuso horário | UTC (simulador e coletor usam o mesmo relógio) |
| Memória | 4 GB |
| CPUs | 2 |
| Disco | 25 GB (qcow2), raiz ext4 sobre LVM com 11,5 GB |
| Perfil de SO no virt-manager | Ubuntu 25.10 (a base do virt-manager ainda não lista o 26.04; afeta só o hardware virtual sugerido) |
| Pacotes extras na instalação | nenhum (sem OpenSSH, sem snaps) |
| Pacotes instalados depois | python3-venv, python3-pip, git |
| Bibliotecas Python | watchdog 7.1.1, cryptography 51.0.1, cffi 2.1.1, pycparser 3.12 (em venv) |

## Isolamento

- [x] Placa de rede removida da VM (verificado: nenhuma `<interface>` na configuração do libvirt)
- [x] OpenSSH removido (`apt purge openssh-server`; verificado na VM: `ssh.service could not be found`, e `ip -br a` mostra só a interface `lo`)
- [x] Snapshot do estado limpo criado: `vm-sem-rede` (17/12/2026 22:14, VM desligada)

A rede (NAT do libvirt) ficou ativa apenas durante a instalação do sistema e dos pacotes. Nessa fase de preparação, o OpenSSH foi instalado temporariamente para acessar a VM pelo terminal do hospedeiro (o console do virt-manager não aceita colar texto), e é removido antes do snapshot. Depois disso, a placa de rede é removida e o snapshot é tirado, e todos os experimentos partem desse snapshot.

## Limitações conhecidas da coleta

O horário de cada evento no CSV do coletor é o momento em que o evento chega ao watchdog, que lê o inotify em lotes. No perfil rápido, vários eventos consecutivos aparecem com o mesmo milissegundo, então a ordem das linhas é confiável, mas a resolução temporal fina não é.
