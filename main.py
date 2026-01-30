"""
RMM/RAT Simulation Framework - Interface de Linha de Comando
"""

import sys
import argparse
import logging
from pathlib import Path
from typing import List
from core.framework import SimulationFramework, FrameworkConfig
from utils.cleanup import get_cleanup_manager


class VerboseFormatter(logging.Formatter):
    """Formatter customizado para modo verbose com cores e símbolos."""
    
    COLORS = {
        logging.DEBUG: '\033[36m',      # Cyan
        logging.INFO: '\033[92m',       # Green
        logging.WARNING: '\033[93m',    # Yellow
        logging.ERROR: '\033[91m',      # Red
        logging.CRITICAL: '\033[95m',   # Magenta
    }
    RESET = '\033[0m'
    
    SYMBOLS = {
        logging.DEBUG: '[*]',
        logging.INFO: '[+]',
        logging.WARNING: '[!]',
        logging.ERROR: '[X]',
        logging.CRITICAL: '[!!!]',
    }
    
    def format(self, record):
        if record.name.startswith('utils.') or record.name.startswith('plugins.'):
            # Formato simplificado para plugins e utils
            symbol = self.SYMBOLS.get(record.levelno, '[*]')
            message = record.getMessage()
            return f"{symbol} {message}"
        else:
            # Formato padrão com timestamp para framework
            return f"[{record.name.split('.')[-1]}] {record.getMessage()}"


def setup_logging(verbose: bool, debug: bool):
    """Configura logging baseado em flags."""
    log_level = logging.DEBUG if debug else (
        logging.INFO if verbose else logging.WARNING
    )
    
    # Logger para arquivo (sempre detalhado)
    file_handler = logging.FileHandler('rmm_blueteam.log')
    file_handler.setLevel(logging.DEBUG)
    file_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    file_handler.setFormatter(file_formatter)
    
    # Logger para console (visual se verbose)
    console_handler = logging.StreamHandler()
    console_handler.setLevel(log_level)
    
    if verbose or debug:
        # Modo verbose: usa formatter customizado
        console_formatter = VerboseFormatter()
    else:
        # Modo normal: apenas WARNING+
        console_formatter = logging.Formatter('%(levelname)s: %(message)s')
    
    console_handler.setFormatter(console_formatter)
    
    # Configura logging
    logger = logging.getLogger()
    logger.setLevel(logging.DEBUG)
    logger.handlers = []  # Remove handlers existentes
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)


def print_banner():
    """Exibe o banner do projeto."""
    banner = """
================================================================================
                   RMM/RAT BLUETEAM SIMULATION TOOLKIT
                         Version 0.1.0 Beta
           Framework para teste de deteccao e bloqueio
          de ferramentas RMM legitimas e RAT maliciosas
================================================================================
    """
    print(banner)


def cmd_list_plugins(framework: SimulationFramework, verbose: bool = False):
    """Lista todos os plugins disponíveis."""
    if verbose:
        print("[*] Modo VERBOSE ativado\n")
    
    print("\n" + "="*80)
    print("PLUGINS DISPONÍVEIS")
    print("="*80)
    
    plugins = framework.get_available_plugins()
    
    if not plugins:
        print("Nenhum plugin carregado.")
        return
    
    # Agrupa por tipo
    rmm_plugins = {k: v for k, v in plugins.items() if v.get('type') == 'rmm'}
    rat_plugins = {k: v for k, v in plugins.items() if v.get('type') == 'rat'}
    
    if rmm_plugins:
        print("\n[RMM - FERRAMENTAS LEGÍTIMAS]")
        for plugin_name, metadata in rmm_plugins.items():
            print(f"  {plugin_name:20} - {metadata.get('name', 'N/A')} v{metadata.get('version', 'N/A')}")
            print(f"    Descrição: {metadata.get('description', 'N/A')}")
            behaviors = metadata.get('behaviors', [])
            if behaviors:
                print(f"    Comportamentos: {', '.join(behaviors[:2])}...")
    
    if rat_plugins:
        print("\n[RAT - MALICIOSOS]")
        for plugin_name, metadata in rat_plugins.items():
            print(f"  {plugin_name:20} - {metadata.get('name', 'N/A')} v{metadata.get('version', 'N/A')}")
            print(f"    Descrição: {metadata.get('description', 'N/A')}")
            behaviors = metadata.get('behaviors', [])
            if behaviors:
                print(f"    Comportamentos: {', '.join(behaviors[:2])}...")
    
    print(f"\nTotal: {len(plugins)} plugins carregados")
    print("="*80 + "\n")


def cmd_run_plugin(framework: SimulationFramework, plugin_name: str, duration: int, config_file: str = None, verbose: bool = False):
    """Executa um plugin específico."""
    print(f"\nExecutando plugin: {plugin_name}")
    print(f"Duração: {duration} segundos")
    
    if verbose:
        print("[*] Modo VERBOSE ativado - mostrando todas as ações\n")
    
    config = {}
    if config_file:
        try:
            import yaml
            with open(config_file, 'r') as f:
                config = yaml.safe_load(f) or {}
            print(f"[+] Configuração carregada de: {config_file}")
        except Exception as e:
            print(f"[!] Aviso: Erro ao carregar config {config_file}: {e}")
    
    success = framework.execute_plugin(plugin_name, duration=duration, config=config)
    
    if success:
        print(f"\n[OK] Plugin {plugin_name} executado com sucesso")
    else:
        print(f"\n[ERRO] Falha na execução do plugin {plugin_name}")
        sys.exit(1)


def cmd_run_all(framework: SimulationFramework, duration: int, verbose: bool = False):
    """Executa todos os plugins sequencialmente."""
    if verbose:
        print("[*] Modo VERBOSE ativado\n")
    
    plugins = list(framework.get_available_plugins().keys())
    
    if not plugins:
        print("Nenhum plugin disponível para executar.")
        sys.exit(1)
    
    print(f"\nExecutando todos os {len(plugins)} plugins...")
    print(f"Duração por plugin: {duration}s")
    
    results = framework.execute_plugin_sequence(plugins, duration=duration, parallel=False)
    
    print("\n" + "="*80)
    print("RESULTADOS")
    print("="*80)
    
    success_count = sum(1 for v in results.values() if v)
    for plugin_name, success in results.items():
        status = "[OK] SUCESSO" if success else "[FALHA]"
        print(f"{plugin_name:20} - {status}")
    
    print(f"\nTotal: {success_count}/{len(results)} plugins executados com sucesso")
    print("="*80 + "\n")


def cmd_run_category(framework: SimulationFramework, category: str, duration: int, verbose: bool = False):
    """Executa plugins de uma categoria (rmm ou rat)."""
    if verbose:
        print("[*] Modo VERBOSE ativado\n")
    
    all_plugins = framework.get_available_plugins()
    plugins = [k for k, v in all_plugins.items() if v.get('type') == category.lower()]
    
    if not plugins:
        print(f"Nenhum plugin do tipo '{category}' encontrado.")
        sys.exit(1)
    
    print(f"\nExecutando {len(plugins)} plugins da categoria '{category.upper()}'...")
    print(f"Duração por plugin: {duration}s")
    
    results = framework.execute_plugin_sequence(plugins, duration=duration, parallel=False)
    
    print("\n" + "="*80)
    print(f"RESULTADOS - {category.upper()}")
    print("="*80)
    
    success_count = sum(1 for v in results.values() if v)
    for plugin_name, success in results.items():
        status = "[OK] SUCESSO" if success else "[FALHA]"
        print(f"{plugin_name:20} - {status}")
    
    print(f"\nTotal: {success_count}/{len(results)} plugins executados com sucesso")
    print("="*80 + "\n")


def cmd_cleanup_artifacts(dry_run: bool = False, ask_confirmation: bool = True, verbose: bool = False):
    """Limpa artifacts rastreados (arquivos e registry)."""
    if verbose:
        print("[*] Modo VERBOSE ativado\n")
    
    cleanup_manager = get_cleanup_manager()
    
    stats = cleanup_manager.get_stats()
    
    if stats['files'] == 0 and stats['directories'] == 0 and stats['registry_keys'] == 0:
        print("\n[OK] Nenhum artifact rastreado para limpeza\n")
        return
    
    print(f"\n[*] Artifacts rastreados:")
    print(f"  • Arquivos: {stats['files']}")
    print(f"  • Diretorios: {stats['directories']}")
    print(f"  • Chaves de Registro: {stats['registry_keys']}")
    
    cleanup_manager.print_tracked_artifacts()
    
    results = cleanup_manager.clean_all(dry_run=dry_run, ask_confirmation=ask_confirmation)


def cmd_cleanup_show(verbose: bool = False):
    """Exibe artifacts rastreados."""
    if verbose:
        print("[*] Modo VERBOSE ativado\n")
    
    cleanup_manager = get_cleanup_manager()
    cleanup_manager.print_tracked_artifacts()


def cmd_cleanup_reset(verbose: bool = False):
    """Reseta rastreamento de artifacts."""
    if verbose:
        print("[*] Modo VERBOSE ativado\n")
    
    cleanup_manager = get_cleanup_manager()
    cleanup_manager.reset()
    print("\n[OK] Rastreamento de artifacts foi resetado\n")


def main():
    """Função principal - Parse de argumentos e execução."""
    parser = argparse.ArgumentParser(
        description='RMM/RAT Blueteam Simulation Toolkit - Framework para teste de sistemas de detecção',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
EXEMPLOS:
  # Listar plugins disponíveis
  python main.py list
  
  # Executar plugin específico por 60 segundos
  python main.py run -p teamviewer -d 60
  
  # Executar todos os plugins RMM
  python main.py run-rmm -d 30
  
  # Executar todos os plugins RAT
  python main.py run-rat -d 45
  
  # Executar todos os plugins com cleanup automático
  python main.py run-all -d 60
  
  # Cleanup de artifacts
  python main.py cleanup show                  # Ver artifacts rastreados
  python main.py cleanup run                   # Limpar interativamente
  python main.py cleanup run --dry-run         # Simular limpeza
  python main.py cleanup run -y                # Limpar sem confirmação
  python main.py cleanup reset                 # Resetar rastreamento
  
  # Modo debug com logs detalhados
  python main.py list -v -g
        """
    )
    
    # Flags globais
    parser.add_argument('-v', '--verbose', action='store_true', help='Modo verboso (mais logs)')
    parser.add_argument('-g', '--debug', action='store_true', help='Modo debug (logs detalhados)')
    
    # Subcomandos
    subparsers = parser.add_subparsers(dest='command', help='Comando a executar')
    
    # Comando: list
    list_parser = subparsers.add_parser('list', help='Lista plugins disponíveis')
    list_parser.add_argument('-v', '--verbose', action='store_true', help='Modo verboso')
    list_parser.add_argument('-g', '--debug', action='store_true', help='Modo debug')
    
    # Comando: run
    run_parser = subparsers.add_parser('run', help='Executa um plugin específico')
    run_parser.add_argument('-v', '--verbose', action='store_true', help='Modo verboso')
    run_parser.add_argument('-g', '--debug', action='store_true', help='Modo debug')
    run_parser.add_argument('-p', '--plugin', required=True, help='Nome do plugin a executar')
    run_parser.add_argument('-d', '--duration', type=int, default=60, help='Duração em segundos (padrão: 60)')
    run_parser.add_argument('-c', '--config', help='Arquivo de configuração YAML')
    
    # Comando: run-all
    runall_parser = subparsers.add_parser('run-all', help='Executa todos os plugins')
    runall_parser.add_argument('-v', '--verbose', action='store_true', help='Modo verboso')
    runall_parser.add_argument('-g', '--debug', action='store_true', help='Modo debug')
    runall_parser.add_argument('-d', '--duration', type=int, default=60, help='Duração por plugin em segundos')
    runall_parser.add_argument('-c', '--config', help='Arquivo de configuração YAML')
    
    # Comando: run-rmm
    runrmm_parser = subparsers.add_parser('run-rmm', help='Executa todos os plugins RMM')
    runrmm_parser.add_argument('-v', '--verbose', action='store_true', help='Modo verboso')
    runrmm_parser.add_argument('-g', '--debug', action='store_true', help='Modo debug')
    runrmm_parser.add_argument('-d', '--duration', type=int, default=60, help='Duração por plugin em segundos')
    
    # Comando: run-rat
    runrat_parser = subparsers.add_parser('run-rat', help='Executa todos os plugins RAT')
    runrat_parser.add_argument('-v', '--verbose', action='store_true', help='Modo verboso')
    runrat_parser.add_argument('-g', '--debug', action='store_true', help='Modo debug')
    runrat_parser.add_argument('-d', '--duration', type=int, default=60, help='Duração por plugin em segundos')
    
    # Comando: cleanup
    cleanup_parser = subparsers.add_parser('cleanup', help='Gerencia cleanup de artifacts')
    cleanup_subparsers = cleanup_parser.add_subparsers(dest='cleanup_command', help='Comando de cleanup')
    
    cleanup_run = cleanup_subparsers.add_parser('run', help='Limpa artifacts rastreados')
    cleanup_run.add_argument('--dry-run', action='store_true', help='Simula limpeza sem deletar')
    cleanup_run.add_argument('-y', '--yes', action='store_true', help='Não pedir confirmação')
    
    cleanup_run.add_argument('-v', '--verbose', action='store_true', help='Modo verboso')
    cleanup_run.add_argument('-g', '--debug', action='store_true', help='Modo debug')
    
    cleanup_show = cleanup_subparsers.add_parser('show', help='Exibe artifacts rastreados')
    cleanup_show.add_argument('-v', '--verbose', action='store_true', help='Modo verboso')
    cleanup_show.add_argument('-g', '--debug', action='store_true', help='Modo debug')
    
    cleanup_reset = cleanup_subparsers.add_parser('reset', help='Reseta rastreamento de artifacts')
    cleanup_reset.add_argument('-v', '--verbose', action='store_true', help='Modo verboso')
    cleanup_reset.add_argument('-g', '--debug', action='store_true', help='Modo debug')
    args = parser.parse_args()
    # Normaliza flags: aceita -v/--verbose e -g/--debug tanto antes quanto depois do subcomando
    effective_verbose = bool(args.verbose) or ('-v' in sys.argv or '--verbose' in sys.argv)
    effective_debug = bool(args.debug) or ('-g' in sys.argv or '--debug' in sys.argv)
    
    # Print banner
    print_banner()
    
    # Setup logging
    setup_logging(effective_verbose, effective_debug)

    # Inicializa framework
    config = FrameworkConfig(verbose=effective_verbose, debug=effective_debug)
    framework = SimulationFramework(config)
    
    # Carrega plugins
    print("Carregando plugins...")
    loaded = framework.load_all_plugins()
    if loaded == 0:
        print("ERRO: Nenhum plugin foi carregado!")
        sys.exit(1)
    print(f"[OK] {loaded} plugin(s) carregado(s) com sucesso\n")
    
    # Executa comando
    try:
        if args.command == 'list':
            cmd_list_plugins(framework, effective_verbose)
        elif args.command == 'run':
            cmd_run_plugin(framework, args.plugin, args.duration, args.config, effective_verbose)

        elif args.command == 'run-all':
            cmd_run_all(framework, args.duration, effective_verbose)

        elif args.command == 'run-rmm':
            cmd_run_category(framework, 'rmm', args.duration, effective_verbose)

        elif args.command == 'run-rat':
            cmd_run_category(framework, 'rat', args.duration, effective_verbose)
        elif args.command == 'cleanup':
            if args.cleanup_command == 'run':
                ask_conf = not args.yes
                cmd_cleanup_artifacts(dry_run=args.dry_run, ask_confirmation=ask_conf, verbose=effective_verbose)
            elif args.cleanup_command == 'show':
                cmd_cleanup_show(verbose=effective_verbose)
            elif args.cleanup_command == 'reset':
                cmd_cleanup_reset(verbose=effective_verbose)
            else:
                cleanup_parser.print_help()
                sys.exit(1)
    
    except KeyboardInterrupt:
        print("\n\n[!] Execução cancelada pelo usuário")
        sys.exit(0)
    except Exception as e:
        print(f"\n[!] Erro na execução: {str(e)}")
        if args.debug:
            import traceback
            traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
