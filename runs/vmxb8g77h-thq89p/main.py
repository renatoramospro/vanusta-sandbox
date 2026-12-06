import sys
from datetime import datetime, date

# Simulação de um banco de dados de vulnerabilidades (OSV/NVD)
VULN_DATABASE = {
    "engine-physics-lib": [
        {
            "id": "CVE-2026-9999",
            "cvss": 9.8,
            "description": "Remote Code Execution via malformed physics collision mesh.",
            "patched_version": "2.1.0",
            "current_version": "2.0.0"
        }
    ],
    "legacy-audio-codec": [
        {
            "id": "CVE-2025-1234",
            "cvss": 9.1,
            "description": "Buffer overflow in audio decoding. NO PATCH AVAILABLE YET (Zero-Day).",
            "patched_version": None,
            "current_version": "1.1.2"
        }
    ]
}

def audit_dependencies(manifest, current_date=date.today()):
    """
    Audita o manifesto de dependências aplicando regras de segurança estritas:
    - Falha o build (sys.exit(1)) se houver CVEs críticos com patch não aplicado (sem allowlist válida).
    - Exige mitigação real e ativa para vulnerabilidades zero-day (sem patch).
    - Suporta allowlist temporária com data de expiração.
    """
    print(f"[*] Iniciando auditoria para o projeto: {manifest['project_name']}")
    critical_with_patch = 0
    critical_zero_day_unmitigated = 0
    build_failed = False

    allowlist = manifest.get("allowlist", {})

    for dep, version in manifest["dependencies"].items():
        print(f" -> Checando dependência: {dep} (versão {version})")
        
        # Verifica allowlist datada
        if dep in allowlist:
            expiry_date_str = allowlist[dep].get("valid_until")
            expiry_date = datetime.strptime(expiry_date_str, "%Y-%m-%d").date()
            if current_date <= expiry_date:
                print(f"   [!] AVISO: Dependência {dep} está na allowlist até {expiry_date}. Bypass temporário aplicado.")
                continue
            else:
                print(f"   [!] ERRO: Allowlist para {dep} EXPIROU em {expiry_date}!")

        if dep in VULN_DATABASE:
            for vuln in VULN_DATABASE[dep]:
                if vuln["cvss"] >= 9.0:
                    if vuln["patched_version"]:
                        critical_with_patch += 1
                        print(f"   [!] ALERTA CRÍTICO COM PATCH: {vuln['id']} (CVSS {vuln['cvss']}) em {dep}")
                        print(f"       Ação exigida: Atualizar imediatamente para a versão {vuln['patched_version']}")
                        build_failed = True
                    else:
                        print(f"   [!] ALERTA CRÍTICO ZERO-DAY (SEM PATCH): {vuln['id']} (CVSS {vuln['cvss']}) em {dep}")
                        # Validação rigorosa de mitigação ativa
                        mitigations = manifest.get("mitigations", {})
                        if dep in mitigations and mitigations[dep].get("active") == True:
                            print(f"       [OK] Mitigação ativa verificada: {mitigations[dep].get('strategy')}")
                        else:
                            critical_zero_day_unmitigated += 1
                            print(f"       [X] ERRO: Nenhuma mitigação ativa encontrada para zero-day em {dep}!")
                            build_failed = True

    return critical_with_patch, critical_zero_day_unmitigated, build_failed

def test_common_misconception_breaking_changes():
    """Demonstra o equívoco comum de atualização cega de dependências."""
    print("\n--- Teste do Equívoco Comum: Atualização Cega vs Breaking Changes ---")
    print("Tentando atualizar biblioteca gráfica de 1.5.0 para 2.0.0...")
    try:
        # Simulação de quebra de contrato de API (breaking change)
        api = "render_mesh_v2" # v1 foi removida na v2.0.0
        if not api.startswith("2."):
            raise RuntimeError("CompilationError: A função 'render_mesh_v1' foi removida na versão 2.0.0.")
    except RuntimeError as e:
        print(f"[Contraexemplo Capturado com Sucesso] A atualização cega falhou: {e}")
        print("-> Justificativa: Atualizar dependências exige testes de regressão e validação de API na engine do jogo.")

if __name__ == "__main__":
    # Cenário de teste padrão onde o build deve falhar por falta de patch e mitigação
    game_manifest = {
        "project_name": "CyberGameEngine",
        "dependencies": {
            "engine-physics-lib": "2.0.0",
            "legacy-audio-codec": "1.1.2",
            "safe-rendering-lib": "4.5.1"
        },
        "mitigations": {
            # Se não isolar o zero-day, o build falha
            "legacy-audio-codec": {"active": False, "strategy": "none"}
        },
        "allowlist": {}
    }

    critical_patch, critical_zeroday, build_failed = audit_dependencies(game_manifest)
    
    print(f"\nResumo da Auditoria:")
    print(f"- CVEs Críticos COM patch não aplicado: {critical_patch}")
    print(f"- CVEs Críticos SEM patch sem mitigação: {critical_zeroday}")
    
    test_common_misconception_breaking_changes()

    if build_failed:
        print("\n[STATUS DO BUILD] Build REPROVADO (Código de Saída: 1).")
        print("Motivo: Vulnerabilidades críticas detectadas sem remediação ou mitigação válida.")
        sys.exit(1) # Corrigido: Retorna código de erro real para o pipeline de CI/CD
    else:
        print("\n[STATUS DO BUILD] Build APROVADO.")
        sys.exit(0)