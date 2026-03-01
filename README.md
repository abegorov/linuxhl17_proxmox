# Развертывание виртуальных машин на Proxmox с помощью Terraform

## Задание

1. Настройте подключение Terraform к Proxmox.
2. Напишите скрипт для развёртывания хотя бы одной виртуальной машины.
3. Укажите параметры ВМ: имя, CPU, RAM, диск, сеть.
4. Запустите terraform apply и проверьте, что ВМ создана.

## Реализация

Задание разделено на два этапа:

- поднятие кластера **Proxmox** с помощью **Vagrant** и **Ansible**;
- поднятие виртуальной машины в кластере с помощью **Terraform**.

Все этапы полностью автоматизированы (включая генерацию паролей, установку **Proxmox**, его настройку, создание и настройку кластера). Скрипт [up.sh](up.sh) можно заменить следующими тремя командами:

```shell
vagrant up
terraform init
terraform apply
```

После выполнения **vargant up** поднимается кластера **Proxmox** из трёх узлов:

- [proxmox-01](https://192.168.56.101)
- [proxmox-02](https://192.168.56.102)
- [proxmox-03](https://192.168.56.103)

Пароль пользователя **root** для подключения к кластеру генерится случайным образом и сохраняется в файле `secrets/root_passwd.txt`. Кластер настроен без общего хранилища (у каждого узла своя **LVM** группа томов **vg_proxmox**).

Для поднятия кластера **Proxmox** запускается [provision.yml](provision.yml) со следующими ролями **Ansible**:

- **apt_config** - перенастраивает зеркала в образе на [mirror.yandex.ru](https://mirror.yandex.ru);
- **locale_gen** - генерит локаль **ru_RU.UTF-8**, которая отсутствует в используемом образе;
- **hosts** - прописывает все узлы из **inventory** в `/etc/hosts`;
- **lvm_group** - создаёт на свободном диске **LVM** группу **vg_proxmox**;
- **proxmox** - устанавливает **Proxmox**, генерит и обновляет пароль **root**, добавляет узлы в кластер, настраивает на них систему хранения и сеть (через **pvesh**).

Для роли **lvm_group** также написан **Ansible** модуль [disk_facts.py](library/disk_facts.py), который собирает информацию о дисках.

Данные роли настраиваются с помощью переменных, определённых в следующих файлах:

- [group_vars/all/ansible.yml](group_vars/all/ansible.yml) - общие переменные **ansible** для всех узлов;
- [group_vars/all/hosts.yml](group_vars/all/hosts.yml) - настройки для роли **hosts** (список узлов, которые нужно добавить в `/etc/hosts`);
- [group_vars/proxmox/lvm_group.yml](group_vars/proxmox/lvm_group.yml) - настройки для роли **lvm_group** (создаёт LVM группу томов **vg_proxmox**);
- [group_vars/proxmox/proxmox.yml](group_vars/proxmox/proxmox.yml) - настройки сети **Proxmox**;
- [host_vars/proxmox-01/proxmox.yml](host_vars/proxmox-01/proxmox.yml) - настройки хранилища **vg_proxmox** в **Proxmox**.

Настройки подключения к кластеру **Proxmox** находятся в файлах [terraform.tfvars](terraform.tfvars) и [providers.tf](providers.tf). Пароль для подключения берётся из файла `secrets/root_passwd.txt`, который генерится **Ansible** автоматически.

Основной скрипт развёртывания виртуальной машины находится в файле [main.tf](main.tf).

## Запуск

Необходимо скачать **VagrantBox** для **cloud-image/debian-13** версии **20260220.2394.0** и добавить его в **Vagrant** под именем **cloud-image/debian-13/20260220.2394.0**. Сделать это можно командами:

```shell
curl -OL https://app.vagrantup.com/cloud-image/boxes/debian-13/versions/20260220.2394.0/providers/virtualbox/amd64/vagrant.box
vagrant box add vagrant.box --name "cloud-image/debian-13/20260220.2394.0"
rm vagrant.box
```

После этого необходимо запустить скрипт [up.sh](up.sh) в папке проекта.

## Проверка

Протестировано в **OpenSUSE Tumbleweed**:

- **Vagrant 2.4.9**
- **VirtualBox 7.2.6_SUSE r172322**
- **Ansible 2.20.2**
- **Python 3.13.12**
- **Jinja2 3.1.6**
- **Terraform 1.14.3**

После запуска скрипта [up.sh](up.sh) в выводе **Terraform** появится идентификатор, имя машины и имя узла, на котором она запущена:

```text
Apply complete! Resources: 1 added, 0 changed, 0 destroyed.

Outputs:

vm_id = 100
vm_name = "proxmox-vm-01"
vm_node_name = "proxmox-01"
```

Можно подключиться к [proxmox-01](https://192.168.56.101) через **WEB** интерфейс и проверить создание машины (имя пользователя **root**, паролем является первое слово в файле `secrets/root_passwd.txt`):

![proxmox-vm-01](images/proxmox-vm-01.png)

Попробуем мигрировать машину на [proxmox-02](https://192.168.56.102):

![Migrate VM 100](images/migrate.png)

Машина успешно мигрировала:

![Migrate proxmox-01 ---> proxmox-02](images/task.png)
