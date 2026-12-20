---
tags:
  - niri-vmware
  - pacman
  - vmware
---

# Установка niri-vmware из репозитория pacman

Подходит для гостевой Arch Linux или CachyOS на **x86_64** в VMware. Пакет добавляет отдельную сессию **Niri (VMware)**. Штатная **Niri** остаётся доступной в SDDM для отката. На обеих сессиях используется одна конфигурация niri.

Пакет собирается на Arch Linux. Сборка `26.04-5.3` требует `libdisplay-info.so=4-64`. Pacman проверит это требование при установке. Доступные версии и соответствующие исходники перечислены на [странице репозитория pacman](https://github.com/AlikNT/niri-vmware/releases/tag/pacman).

## 1. Скачать и проверить открытый ключ

Выполните на машине, куда устанавливаете пакет.

```bash
curl -fL https://raw.githubusercontent.com/AlikNT/niri-vmware/v1.1.0/packaging/niri-vmware.asc -o niri-vmware.asc
gpg --show-keys --with-fingerprint niri-vmware.asc
```

Сверьте **полный отпечаток основного ключа** с опубликованным в [инструкции проекта](https://github.com/AlikNT/niri-vmware/blob/v1.1.0/packaging/README.md).

```text
BD91 2C5B 6099 1C95 6173 B411 7BE0 0280 A730 FACD
```

Если отпечаток совпал, добавьте ключ в связку pacman и подтвердите доверие к нему.

```bash
sudo pacman-key --add niri-vmware.asc
sudo pacman-key --lsign-key BD912C5B60991C956173B4117BE00280A730FACD
```

## 2. Подключить репозиторий

Откройте настройки через `sudoedit /etc/pacman.conf`. Добавьте в конец файла одну секцию. Если секция уже есть, проверьте её содержимое.

```ini
[niri-vmware]
SigLevel = Required TrustedOnly
Server = https://github.com/AlikNT/niri-vmware/releases/download/pacman
```

Этот режим требует доверенные подписи и для базы, и для пакетов. Сохраните его при диагностике ошибок. [Справка pacman.conf](https://man.archlinux.org/man/pacman.conf.5.en).

## 3. Установить и проверить

```bash
sudo pacman -Syu niri-vmware
pacman -Q niri niri-vmware libdisplay-info
niri-vmware-doctor
```

После успешной диагностики сохраните работу, выйдите из сессии и выберите **Niri (VMware)** в SDDM. Проверьте службу и журнал.

```bash
systemctl --user is-active niri-vmware.service
journalctl --user -b -u niri-vmware.service --no-pager -n 40
```

Для отдельного замера аппаратного курсора запустите `./tools/check-vmware-cursor` из клона проекта. Во время замера двигайте мышью три секунды. В тестовой ВМ слой курсора был активен в 60 из 60 замеров. Плавность и положение точки клика можно оценить рядом с обычными элементами интерфейса.

## Обновление и откат

- **Обновление.** Выполните `sudo pacman -Syu`. После обновления пакета или предупреждения хука запустите `niri-vmware-doctor` до выхода из текущей сессии.
- **Pacman сообщает о несовместимой библиотеке.** Дождитесь сборки для нужной версии или [соберите пакет локально](https://github.com/AlikNT/niri-vmware#build-and-install) под библиотеки этой машины. Системные зависимости должны обновляться вместе в одной полной транзакции.
- **Сессия не запускается.** Выберите штатную **Niri** в SDDM. Если подключённый репозиторий мешает обновить систему, удалите или закомментируйте его секцию в `/etc/pacman.conf`. Дальше можно собрать пакет локально или удалить его командой `sudo pacman -R niri-vmware`.
- **Ошибка загрузки базы или подписи.** Проверьте, завершился ли запуск [Arch repository](https://github.com/AlikNT/niri-vmware/actions/workflows/pacman.yml). Во время замены файлов обновление базы может кратковременно завершиться ошибкой. Повторите полное обновление после окончания публикации. Если ошибка сохраняется, проверьте отпечаток ключа и адрес репозитория.

См. [Обслуживание репозитория niri-vmware](%D0%9E%D0%B1%D1%81%D0%BB%D1%83%D0%B6%D0%B8%D0%B2%D0%B0%D0%BD%D0%B8%D0%B5%20%D1%80%D0%B5%D0%BF%D0%BE%D0%B7%D0%B8%D1%82%D0%BE%D1%80%D0%B8%D1%8F%20niri-vmware.md).
