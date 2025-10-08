#!/usr/bin/env python3  
"""  
UCIS XML覆盖率数据可视化转换器  
将UCIS格式的XML覆盖率文件转换为交互式HTML可视化报告  
"""  

import xml.etree.ElementTree as ET  
import json  
import os  
import argparse  
from datetime import datetime  
from typing import Dict, List, Any  

class UCISVisualizer:  
    def __init__(self):  
        self.source_files = {}  
        self.coverage_data = {}  
        
    def parse_ucis_xml(self, xml_file_path: str) -> Dict[str, Any]:  
        """解析UCIS XML文件"""  
        try:  
            tree = ET.parse(xml_file_path)  
            root = tree.getroot()  
            
            # 解析源文件信息  
            self._parse_source_files(root)  
            
            # 解析覆盖率数据  
            self._parse_coverage_data(root)  
            
            return {  
                'source_files': self.source_files,  
                'coverage_data': self.coverage_data,  
                'metadata': self._parse_metadata(root)  
            }  
            
        except ET.ParseError as e:  
            print(f"XML解析错误: {e}")  
            return {}  
        except Exception as e:  
            print(f"解析文件时发生错误: {e}")  
            return {}  
    
    def _parse_source_files(self, root: ET.Element):  
        """解析源文件信息"""  
        for source_file in root.findall('.//sourceFiles'):  
            file_id = source_file.get('id')  
            file_name = source_file.get('fileName')  
            if file_id and file_name:  
                self.source_files[file_id] = file_name  
    
    def _parse_metadata(self, root: ET.Element) -> Dict[str, Any]:  
        """解析元数据"""  
        metadata = {}  
        history_node = root.find('.//historyNodes')  
        if history_node is not None:  
            metadata = {  
                'written_by': root.get('writtenBy', 'Unknown'),  
                'written_time': root.get('writtenTime', 'Unknown'),  
                'user_name': history_node.get('userName', 'Unknown'),  
                'date': history_node.get('date', 'Unknown'),  
                'tool': history_node.get('vendorTool', 'Unknown')  
            }  
        return metadata  
    
    def _parse_coverage_data(self, root: ET.Element):  
        """解析覆盖率数据"""  
        instance_coverages = root.find('.//instanceCoverages')  
        if instance_coverages is None:  
            return  
            
        covergroup_coverage = instance_coverages.find('.//covergroupCoverage')  
        if covergroup_coverage is None:  
            return  
            
        for cg_instance in covergroup_coverage.findall('.//cgInstance'):  
            cg_data = self._parse_covergroup_instance(cg_instance)  
            if cg_data:  
                self.coverage_data[cg_data['name']] = cg_data  
    
    def _parse_covergroup_instance(self, cg_instance: ET.Element) -> Dict[str, Any]:  
        """解析单个covergroup实例"""  
        cg_name = cg_instance.get('name', 'Unknown')  
        cg_data = {  
            'name': cg_name,  
            'coverpoints': {}  
        }  
        
        # 解析coverpoint  
        for coverpoint in cg_instance.findall('.//coverpoint'):  
            cp_name = coverpoint.get('name', 'Unknown')  
            cp_data = self._parse_coverpoint(coverpoint)  
            if cp_data:  
                cg_data['coverpoints'][cp_name] = cp_data  
                
        return cg_data  
    
    def _parse_coverpoint(self, coverpoint: ET.Element) -> Dict[str, Any]:  
        """解析单个coverpoint"""  
        cp_name = coverpoint.get('name', 'Unknown')  
        cp_data = {  
            'name': cp_name,  
            'bins': []  
        }  
        
        # 解析bins  
        for bin_elem in coverpoint.findall('.//coverpointBin'):  
            bin_name = bin_elem.get('name', 'Unknown')  
            bin_type = bin_elem.get('type', 'bins')  
            
            # 查找覆盖率计数  
            coverage_count = 0  
            contents = bin_elem.find('.//contents')  
            if contents is not None:  
                coverage_count = int(contents.get('coverageCount', 0))  
            
            cp_data['bins'].append({  
                'name': bin_name,  
                'type': bin_type,  
                'coverage_count': coverage_count,  
                'hit': coverage_count > 0  
            })  
            
        return cp_data  
    
    def calculate_coverage_statistics(self, coverage_data: Dict[str, Any]) -> Dict[str, Any]:  
        """计算覆盖率统计信息"""  
        stats = {  
            'total_covergroups': 0,  
            'total_coverpoints': 0,  
            'total_bins': 0,  
            'covered_bins': 0,  
            'overall_coverage': 0.0,  
            'covergroup_details': []  
        }  
        
        for cg_name, cg_data in coverage_data.items():  
            cg_stats = {  
                'name': cg_name,  
                'coverpoints': 0,  
                'bins': 0,  
                'covered_bins': 0,  
                'coverage': 0.0  
            }  
            
            for cp_name, cp_data in cg_data['coverpoints'].items():  
                cg_stats['coverpoints'] += 1  
                stats['total_coverpoints'] += 1  
                
                for bin_data in cp_data['bins']:  
                    cg_stats['bins'] += 1  
                    stats['total_bins'] += 1  
                    
                    if bin_data['hit']:  
                        cg_stats['covered_bins'] += 1  
                        stats['covered_bins'] += 1  
            
            # 计算covergroup覆盖率  
            if cg_stats['bins'] > 0:  
                cg_stats['coverage'] = (cg_stats['covered_bins'] / cg_stats['bins']) * 100  
            
            stats['covergroup_details'].append(cg_stats)  
            stats['total_covergroups'] += 1  
        
        # 计算总体覆盖率  
        if stats['total_bins'] > 0:  
            stats['overall_coverage'] = (stats['covered_bins'] / stats['total_bins']) * 100  
            
        return stats  
    
    def generate_html_report(self, xml_file_path: str, output_file: str = None):  
        """生成HTML可视化报告"""  
        # 解析XML文件  
        data = self.parse_ucis_xml(xml_file_path)  
        if not data:  
            print("无法解析XML文件")  
            return  
            
        # 计算统计信息  
        stats = self.calculate_coverage_statistics(data['coverage_data'])  
        
        # 生成输出文件名  
        if output_file is None:  
            base_name = os.path.splitext(xml_file_path)[0]  
            output_file = f"{base_name}_coverage_report.html"  
        
        # 生成HTML内容  
        html_content = self._generate_html_content(data, stats, xml_file_path)  
        
        # 写入文件  
        with open(output_file, 'w', encoding='utf-8') as f:  
            f.write(html_content)  
            
        print(f"覆盖率报告已生成: {output_file}")  
        return output_file  
    def _generate_html_content(self, data: Dict[str, Any], stats: Dict[str, Any], xml_file_path: str) -> str:
        """生成HTML内容"""
        return f"""  
    <!DOCTYPE html>  
    <html lang="zh-CN">  
    <head>  
        <meta charset="UTF-8">  
        <meta name="viewport" content="width=device-width, initial-scale=1.0">  
        <title>覆盖率报告 - {os.path.basename(xml_file_path)}</title>  
        <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>  
        <style>  
            /* 样式内容省略 */
        </style>  
    </head>  
    <body>  
        <div class="container">  
            <div class="header">  
                <h1>🔍 覆盖率分析报告</h1>  
                <div class="subtitle">  
                    源文件: {os.path.basename(xml_file_path)} | 生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  
                </div>  
            </div>  
            
            <div class="summary-cards">  
                <div class="card">  
                    <h3>总体覆盖率</h3>  
                    <div class="value coverage-value">{stats['overall_coverage']:.1f}%</div>  
                    <div class="progress-bar">  
                        <div class="progress" style="width: {stats['overall_coverage']}%"></div>  
                    </div>  
                </div>  
                <div class="card">  
                    <h3>CoverGroups</h3>  
                    <div class="value">{stats['total_covergroups']}</div>  
                </div>  
                <div class="card">  
                    <h3>CoverPoints</h3>  
                    <div class="value">{stats['total_coverpoints']}</div>  
                </div>  
                <div class="card">  
                    <h3>覆盖的Bins</h3>  
                    <div class="value">{stats['covered_bins']} / {stats['total_bins']}</div>  
                </div>  
            </div>  
            
            <div class="chart-container">  
                <canvas id="coverageChart"></canvas>  
            </div>  
            
            <div class="details-section">  
                <h2>详细覆盖率数据</h2>  
                {self._generate_details_html(stats)}  
            </div>  
            
            <div class="metadata">  
                <h3>📋 元数据信息</h3>  
                {self._generate_metadata_html(data['metadata'])}  
            </div>  
        </div>  

        <script>  
            // 初始化图表  
            const ctx = document.getElementById('coverageChart').getContext('2d');  
            const coverageData = {json.dumps(self._prepare_chart_data(stats))};  
            
            new Chart(ctx, {{  
                type: 'doughnut',  
                data: {{  
                    labels: coverageData.labels,  
                    datasets: [{{  
                        data: coverageData.data,  
                        backgroundColor: coverageData.colors,  
                        borderWidth: 2,  
                        borderColor: '#fff'  
                    }}]  
                }},  
                options: {{  
                    responsive: true,  
                    plugins: {{  
                        legend: {{  
                            position: 'bottom',  
                        }},  
                        title: {{  
                            display: true,  
                            text: '覆盖率分布'  
                        }}  
                    }}  
                }});  
            }});  
            
            // 添加简单的交互功能  
            document.querySelectorAll('.covergroup-header').forEach(header => {{  
                header.addEventListener('click', function() {{  
                    const content = this.nextElementSibling;  
                    content.style.display = content.style.display === 'none' ? 'block' : 'none';  
                }});  
            }});  
        </script>  
    </body>  
    </html>  
    """  # 确保HTML字符串正确关闭