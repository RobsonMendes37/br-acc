#!/usr/bin/env python3
"""
Auditoria completa de todos os datasets do projeto br-acc
Verifica: tamanho, colunas, nulos, tipos, valores inválidos
"""

import os
import json
import csv
import sys
from pathlib import Path
from collections import defaultdict
import re

# Adiciona o src do ETL ao path
etl_root = Path(__file__).parent.parent / "etl"
sys.path.insert(0, str(etl_root / "src"))

DATA_DIR = etl_root / "data"
REPORT_PATH = Path(__file__).parent.parent / ".agents" / "tasks" / "dataset-audit-report.md"

def validate_cnpj(cnpj_str):
    """Valida formato básico de CNPJ"""
    if not cnpj_str or str(cnpj_str).strip() == '':
        return None
    cnpj = re.sub(r'\D', '', str(cnpj_str))
    return len(cnpj) == 14

def validate_cpf(cpf_str):
    """Valida formato básico de CPF"""
    if not cpf_str or str(cpf_str).strip() == '':
        return None
    cpf = re.sub(r'\D', '', str(cpf_str))
    return len(cpf) == 11

def validate_date(date_str):
    """Valida se parece uma data"""
    if not date_str or str(date_str).strip() == '':
        return None
    date_patterns = [
        r'\d{4}-\d{2}-\d{2}',  # YYYY-MM-DD
        r'\d{2}/\d{2}/\d{4}',  # DD/MM/YYYY
        r'\d{8}',              # YYYYMMDD
    ]
    return any(re.match(p, str(date_str)) for p in date_patterns)

def analyze_csv(filepath, max_rows=10000):
    """Analisa um arquivo CSV"""
    result = {
        'file': str(filepath.relative_to(DATA_DIR.parent)),
        'type': 'CSV',
        'exists': filepath.exists(),
        'size_mb': 0,
        'rows': 0,
        'columns': [],
        'issues': [],
        'sample': []
    }
    
    if not filepath.exists():
        result['issues'].append("Arquivo não encontrado")
        return result
    
    result['size_mb'] = round(filepath.stat().st_size / (1024 * 1024), 2)
    
    if result['size_mb'] == 0:
        result['issues'].append("Arquivo vazio")
        return result
    
    try:
        # Tenta detectar encoding
        encodings = ['utf-8', 'latin-1', 'iso-8859-1', 'cp1252']
        content = None
        used_encoding = None
        
        for enc in encodings:
            try:
                with open(filepath, 'r', encoding=enc) as f:
                    content = f.read(1024 * 100)  # Primeiros 100KB
                    used_encoding = enc
                    break
            except UnicodeDecodeError:
                continue
        
        if content is None:
            result['issues'].append("Erro de encoding - não conseguiu ler")
            return result
        
        # Detecta delimitador
        sniffer = csv.Sniffer()
        try:
            delimiter = sniffer.sniff(content.split('\n')[0]).delimiter
        except:
            delimiter = ','
        
        # Lê o arquivo
        with open(filepath, 'r', encoding=used_encoding) as f:
            reader = csv.DictReader(f, delimiter=delimiter)
            
            result['columns'] = reader.fieldnames or []
            
            if not result['columns']:
                result['issues'].append("Nenhuma coluna encontrada")
                return result
            
            # Estatísticas por coluna
            col_stats = {col: {'nulls': 0, 'empties': 0, 'total': 0, 'samples': []} for col in result['columns']}
            
            for i, row in enumerate(reader):
                if i >= max_rows:
                    result['issues'].append(f"Análise limitada a {max_rows} linhas (arquivo maior)")
                    break
                
                result['rows'] += 1
                
                if i < 3:
                    result['sample'].append(row)
                
                for col in result['columns']:
                    col_stats[col]['total'] += 1
                    val = row.get(col, '')
                    
                    if val is None or val == 'None':
                        col_stats[col]['nulls'] += 1
                    elif str(val).strip() == '':
                        col_stats[col]['empties'] += 1
                    elif len(col_stats[col]['samples']) < 3:
                        col_stats[col]['samples'].append(str(val)[:50])
            
            # Analisa problemas
            for col, stats in col_stats.items():
                null_pct = (stats['nulls'] / stats['total'] * 100) if stats['total'] > 0 else 0
                empty_pct = (stats['empties'] / stats['total'] * 100) if stats['total'] > 0 else 0
                
                if null_pct > 50:
                    result['issues'].append(f"Coluna '{col}': {null_pct:.1f}% de valores nulos")
                if empty_pct > 50:
                    result['issues'].append(f"Coluna '{col}': {empty_pct:.1f}% de valores vazios")
                
                # Validações específicas
                if 'cnpj' in col.lower():
                    samples = [s for s in stats['samples'] if s]
                    invalid = [s for s in samples if validate_cnpj(s) == False]
                    if invalid:
                        result['issues'].append(f"Coluna '{col}': CNPJs inválidos detectados (ex: {invalid[0]})")
                
                if 'cpf' in col.lower():
                    samples = [s for s in stats['samples'] if s]
                    invalid = [s for s in samples if validate_cpf(s) == False]
                    if invalid:
                        result['issues'].append(f"Coluna '{col}': CPFs inválidos detectados (ex: {invalid[0]})")
                
                if 'data' in col.lower() or 'date' in col.lower():
                    samples = [s for s in stats['samples'] if s]
                    invalid = [s for s in samples if validate_date(s) == False]
                    if invalid:
                        result['issues'].append(f"Coluna '{col}': Datas inválidas detectadas (ex: {invalid[0]})")
        
        if result['rows'] == 0:
            result['issues'].append("Arquivo sem dados (só header)")
        
    except Exception as e:
        result['issues'].append(f"Erro ao processar: {str(e)}")
    
    return result

def analyze_json(filepath):
    """Analisa um arquivo JSON"""
    result = {
        'file': str(filepath.relative_to(DATA_DIR.parent)),
        'type': 'JSON',
        'exists': filepath.exists(),
        'size_mb': 0,
        'structure': None,
        'records': 0,
        'issues': []
    }
    
    if not filepath.exists():
        result['issues'].append("Arquivo não encontrado")
        return result
    
    result['size_mb'] = round(filepath.stat().st_size / (1024 * 1024), 2)
    
    if result['size_mb'] == 0:
        result['issues'].append("Arquivo vazio")
        return result
    
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        if isinstance(data, list):
            result['records'] = len(data)
            result['structure'] = 'array'
            if data and isinstance(data[0], dict):
                result['keys'] = list(data[0].keys())
        elif isinstance(data, dict):
            result['structure'] = 'object'
            result['keys'] = list(data.keys())
            # Se é um objeto com uma chave que é array
            for key, val in data.items():
                if isinstance(val, list):
                    result['records'] = len(val)
                    break
        
        if result['records'] == 0 and result['structure'] == 'array':
            result['issues'].append("Array vazio")
        
    except json.JSONDecodeError as e:
        result['issues'].append(f"JSON inválido: {str(e)}")
    except Exception as e:
        result['issues'].append(f"Erro ao processar: {str(e)}")
    
    return result

def scan_directory(base_path):
    """Escaneia recursivamente procurando datasets"""
    datasets = []
    
    for root, dirs, files in os.walk(base_path):
        # Pula .venv e outras pastas ocultas
        dirs[:] = [d for d in dirs if not d.startswith('.') and d != '__pycache__']
        
        for file in files:
            filepath = Path(root) / file
            
            # Pula arquivos temporários e metadados
            if file.startswith('.') or file == 'download_manifest.json' or file == '.checkpoint':
                continue
            
            if file.endswith('.csv'):
                datasets.append(analyze_csv(filepath))
            elif file.endswith('.json'):
                datasets.append(analyze_json(filepath))
    
    return datasets

def generate_report(datasets):
    """Gera relatório markdown"""
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    
    with open(REPORT_PATH, 'w', encoding='utf-8') as f:
        f.write("# Relatório de Auditoria dos Datasets - br-acc\n\n")
        f.write(f"**Gerado em:** {Path(__file__).name}\n\n")
        f.write("---\n\n")
        
        # Sumário
        f.write("## 📊 Sumário Executivo\n\n")
        total_files = len(datasets)
        total_issues = sum(len(d['issues']) for d in datasets)
        total_size = sum(d.get('size_mb', 0) for d in datasets)
        
        csvs = [d for d in datasets if d['type'] == 'CSV']
        jsons = [d for d in datasets if d['type'] == 'JSON']
        
        total_rows = sum(d.get('rows', 0) for d in csvs)
        total_records = sum(d.get('records', 0) for d in jsons)
        
        f.write(f"- **Total de arquivos analisados:** {total_files}\n")
        f.write(f"- **Tamanho total:** {total_size:.2f} MB\n")
        f.write(f"- **CSVs:** {len(csvs)} arquivos, {total_rows:,} linhas\n")
        f.write(f"- **JSONs:** {len(jsons)} arquivos, {total_records:,} registros\n")
        f.write(f"- **Issues encontrados:** {total_issues}\n\n")
        
        # Agrupa por fonte
        by_source = defaultdict(list)
        for d in datasets:
            source = d['file'].split('/')[2] if len(d['file'].split('/')) > 2 else 'root'
            by_source[source].append(d)
        
        f.write("## 📁 Análise por Fonte\n\n")
        
        for source in sorted(by_source.keys()):
            files = by_source[source]
            f.write(f"### {source.upper()}\n\n")
            
            for dataset in files:
                icon = "🔴" if dataset['issues'] else "🟢"
                f.write(f"{icon} **{dataset['file']}**\n\n")
                f.write(f"- Tipo: {dataset['type']}\n")
                f.write(f"- Tamanho: {dataset.get('size_mb', 0):.2f} MB\n")
                
                if dataset['type'] == 'CSV':
                    f.write(f"- Linhas: {dataset.get('rows', 0):,}\n")
                    f.write(f"- Colunas: {len(dataset.get('columns', []))}\n")
                    if dataset.get('columns'):
                        f.write(f"- Headers: `{', '.join(dataset['columns'][:5])}")
                        if len(dataset['columns']) > 5:
                            f.write(f"... (+{len(dataset['columns'])-5})`\n")
                        else:
                            f.write("`\n")
                
                elif dataset['type'] == 'JSON':
                    f.write(f"- Estrutura: {dataset.get('structure', 'N/A')}\n")
                    f.write(f"- Registros: {dataset.get('records', 0):,}\n")
                    if dataset.get('keys'):
                        f.write(f"- Chaves: `{', '.join(dataset['keys'][:5])}")
                        if len(dataset['keys']) > 5:
                            f.write(f"... (+{len(dataset['keys'])-5})`\n")
                        else:
                            f.write("`\n")
                
                if dataset['issues']:
                    f.write("\n**⚠️ Issues:**\n")
                    for issue in dataset['issues']:
                        f.write(f"  - {issue}\n")
                
                f.write("\n")
        
        # Problemas críticos
        critical = [d for d in datasets if any('vazio' in i.lower() or 'erro' in i.lower() for i in d['issues'])]
        if critical:
            f.write("## 🚨 Problemas Críticos\n\n")
            for d in critical:
                f.write(f"- **{d['file']}**: {', '.join(d['issues'])}\n")
            f.write("\n")
        
        # Recomendações
        f.write("## 💡 Recomendações\n\n")
        
        empty_dirs = []
        for source in by_source.keys():
            files = by_source[source]
            if all(d.get('size_mb', 0) == 0 for d in files):
                empty_dirs.append(source)
        
        if empty_dirs:
            f.write(f"1. **Diretórios vazios/incompletos:** {', '.join(empty_dirs)}\n")
        
        high_null_files = [d for d in datasets if any('nulos' in i or 'vazios' in i for i in d['issues'])]
        if high_null_files:
            f.write(f"2. **Arquivos com alta taxa de campos nulos:** {len(high_null_files)} arquivos\n")
        
        invalid_format = [d for d in datasets if any('inválido' in i.lower() for i in d['issues'])]
        if invalid_format:
            f.write(f"3. **Dados com formato inválido:** {len(invalid_format)} arquivos necessitam limpeza\n")
        
        f.write("\n---\n")
        f.write("\n*Auditoria automática - br-acc*\n")
    
    print(f"\n✅ Relatório gerado: {REPORT_PATH}")

def main():
    print("🔍 Iniciando auditoria de datasets...\n")
    print(f"📂 Diretório base: {DATA_DIR}\n")
    
    if not DATA_DIR.exists():
        print(f"❌ Diretório não encontrado: {DATA_DIR}")
        return
    
    datasets = scan_directory(DATA_DIR)
    
    print(f"\n📊 Analisados: {len(datasets)} arquivos")
    print(f"🟢 Sem issues: {len([d for d in datasets if not d['issues']])}")
    print(f"🔴 Com issues: {len([d for d in datasets if d['issues']])}")
    
    generate_report(datasets)
    
    print(f"\n📄 Relatório salvo em: {REPORT_PATH}")

if __name__ == '__main__':
    main()
