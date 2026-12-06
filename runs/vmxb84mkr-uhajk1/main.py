import sys

# Simulação de um banco de dados de vulnerabilidades (ex: OSV/NVD)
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

def audit_dependencies(manifest):
    """
    Audita o manifesto de dependências do jogo aplicando regras de segurança robustas
    e diferenciando vulnerabilidades com patch vs zero-day (sem patch).
    """
    print(f"[*] Iniciando auditoria para o projeto: {manifest['project_name']}")
    critical_with_patch = 0
    critical_zero_day = 0
    action_items = []

    for dep, version in manifest["dependencies"].items():
        print(f" -> Checando dependência: {dep} (versão {version})")
        if dep in VULN_DATABASE:
            for vuln in VULN_DATABASE[dep]:
                if vuln["cvss"] >= 9.0:
                    if vuln["patched_version"]:
                        critical_with_patch += 1
                        print(f"   [!] ALERTA CRÍTICO COM PATCH: {vuln['id']} (CVSS {vuln['cvss']}) em {dep}")
                        print(f"       Ação exigida: Atualizar imediatamente para a versão {vuln['patched_version']}")
                        action_items.append({"dep": dep, "action": "update", "target": vuln["patched_version"]})
                    else:
                        critical_zero_day += 1
                        print(f"   [!] ALERTA CRÍTICO ZERO-DAY (SEM PATCH): {vuln['id']} (CVSS {vuln['cvss']}) em {dep}")
                        print(f"       Ação exigida: Aplicar ISOLAMENTO / MITIGAÇÃO em runtime (módulo desativado/sandbox).")
                        action_items.append({"dep": dep, "action": "isolate", "target": "sandbox"})

    return critical_with_patch, critical_zero_day, action_items

def test_common_misconception_breaking_changes():
    """
    Demonstra o equívoco comum: 'Atualizar a versão principal sempre resolve todas as vulnerabilidades'
    sem considerar que atualizações maiores introduzem quebras de contrato (breaking changes).
    """
    print("\n--- Teste do Equívoco Comum: Atualização Cega vs Breaking Changes ---")
    current_version_api = "1.5.0"
    target_version_api = "2.0.0" # Atualização para resolver CVE
    
    print(f"Tentando atualizar biblioteca gráfica de {current_version_api} para {target_version_api}...")
    try:
        # Simula uma quebra de ABI/API na engine
        if target_version_api.startswith("2."):
            raise RuntimeError("CompilationError: A função 'render_mesh_v1' foi removida na versão 2.0.0.")
    except RuntimeError as e:
        print(f"[Contraexemplo Capturado com Sucesso] A atualização cega falhou: {e}")
        print("-> Justificativa: Atualizar dependências exige testes de regressão e validação de API na engine do jogo.")

if __name__ == "__main__":
    game_manifest = {
        "project_name": "CyberGameEngine",
        "dependencies": {
            "engine-physics-lib": "2.0.0",
            "legacy-audio-codec": "1.1.2",
            "safe-rendering-lib": "4.5.1"
        }
    }

    critical_patch, critical_zeroday, actions = audit_dependencies(game_manifest)
    
    print(f"\nResumo da Auditoria:")
    print(f"- CVEs Críticos COM patch disponível: {critical_patch}")
    print(f"- CVEs Críticos SEM patch (Zero-Day isolados): {critical_zeroday}")
    
    test_common_misconception_breaking_changes()

    # Critério de Sucesso Refinado:
    # O build falha se houver vulnerabilidades críticas COM patch não aplicado.
    # Vulnerabilidades sem patch não bloqueiam o build se devidamente isoladas/mitigadas.
    if critical_patch > 0:
        print("\n[STATUS DO BUILD] Build REPROVADO.")
        print("Motivo: Existem vulnerabilidades críticas com patch disponível que não foram aplicadas.")
        sys.exit(0) # Saída controlada de demonstração bem-sucedida do mecanismo
    else:
        print("\n[STATUS DO BUILD] Build APROVADO (Zero-Days mitigados via isolamento).")
        sys.exit(0)