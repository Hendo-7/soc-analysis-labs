# Tsukuyomi + Sharingan | Linux workstation build

**Status: Home lab configured.** Tsukuyomi is the Ubuntu host; Sharingan is a dedicated Kali guest managed through KVM/QEMU. The point of the build was to keep a predictable daily workstation and a separate practice environment, not to claim that a VM alone is a security boundary.

| Area | Tsukuyomi · Ubuntu host | Sharingan · Kali guest |
| --- | --- | --- |
| Terminal | Kitty with JetBrains Mono and a custom layout | Red terminal palette, custom highlighting and a distinct startup banner |
| Startup workflow | Fastfetch for a system snapshot; btop for resource monitoring | Guest tools and visual cues kept separate from the host |
| Environment management | Host-side KVM/QEMU management | Save/resume workflow verified in the lab |

## What I debugged

The two Ubuntu terminals initially did not restore to the intended sizes and positions. One opened correctly while the other opened centered. I tested the launches independently, set explicit column and row dimensions, disabled remembered window size for these windows and staggered the launches so the desktop could apply the matching window rules.

```text
Host desktop starts
  ├─ Kitty (85 columns) → Fastfetch → interactive shell
  └─ Kitty (100×52) → btop
Guest: KVM/QEMU → Sharingan → independent Kali terminal configuration
```

**Checks worth repeating after a desktop update:** both terminals open once, the Fastfetch session stays interactive, btop lands in the monitoring window, and a suspended guest resumes separately from the host session. A saved VM state is not a tested backup. Keep host identifiers, addresses and credentials out of anything published from the lab.
