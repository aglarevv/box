# -*- coding: utf-8 -*-
"""
ToolBox 许可证管理系统
功能：管理整个工具箱的许可证，而不是单个模块的许可证
"""

import os
import json
import hashlib
import base64
import logging
from datetime import datetime, timedelta
from typing import Dict, Tuple

logger = logging.getLogger(__name__)


class SimpleCrypto:
    """简单的加密解密类，兼容Python 3.6以上"""
    
    def __init__(self, secret: str = "TOOLBOX_SECRET_2024"):
        """初始化加密器"""
        self.secret = secret.encode('utf-8')
    
    def _xor_encrypt_decrypt(self, data: bytes, key: bytes) -> bytes:
        """使用XOR进行加密/解密"""
        key_len = len(key)
        result = bytearray()
        for i, byte in enumerate(data):
            result.append(byte ^ key[i % key_len])
        return bytes(result)
    
    def encrypt(self, text: str) -> str:
        """加密文本"""
        data = text.encode('utf-8')
        key = hashlib.sha256(self.secret).digest()[:32]
        encrypted = self._xor_encrypt_decrypt(data, key)
        return base64.b64encode(encrypted).decode('utf-8')
    
    def decrypt(self, token: str) -> str:
        """解密文本"""
        try:
            encrypted = base64.b64decode(token.encode('utf-8'))
            key = hashlib.sha256(self.secret).digest()[:32]
            decrypted = self._xor_encrypt_decrypt(encrypted, key)
            return decrypted.decode('utf-8')
        except Exception as e:
            raise ValueError(f"解密失败: {e}")


class ToolBoxLicenseManager:
    """ToolBox许可证管理器 - 单例模式"""
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        """初始化许可证管理器"""
        if not self._initialized:
            self.license_file = self._get_license_path()
            self.trial_days = 366
            self.crypto = SimpleCrypto()
            self._license_data = None
            self._initialized = True
            self._init_license_system()
    
    def _get_license_path(self) -> str:
        """获取许可证文件路径"""
        # 优先使用项目根目录
        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
        license_dir = os.path.join(base_dir, 'data')
        os.makedirs(license_dir, exist_ok=True)
        return os.path.join(license_dir, 'toolbox.lic')
    
    def _init_license_system(self):
        """初始化许可证系统"""
        if not os.path.exists(self.license_file):
            self._create_trial_license()
            logger.info(f"✓ 创建新的ToolBox许可证: {self.license_file}")
    
    def _create_trial_license(self):
        """创建试用许可证"""
        try:
            create_time = datetime.now()
            expire_time = create_time + timedelta(days=self.trial_days)
            
            license_data = {
                "type": "TRIAL",
                "product": "ToolBox",
                "version": "1.0",
                "create_time": create_time.isoformat(),
                "expire_time": expire_time.isoformat(),
                "machine_id": self._get_machine_id(),
                "signature": self._generate_signature("TRIAL")
            }
            
            encrypted_data = self.crypto.encrypt(json.dumps(license_data))
            
            license_dir = os.path.dirname(self.license_file)
            os.makedirs(license_dir, exist_ok=True)
            
            with open(self.license_file, 'w', encoding='utf-8') as f:
                f.write(encrypted_data)
            
            logger.info(f"✓ ToolBox试用许可证已创建，有效期至: {expire_time.strftime('%Y-%m-%d %H:%M:%S')}")
            self._license_data = license_data
            
        except Exception as e:
            logger.error(f"✗ 创建许可证失败: {e}")
    
    def _get_machine_id(self) -> str:
        """获取机器标识"""
        try:
            import platform
            import socket
            machine_info = f"{platform.node()}-{platform.system()}-{platform.release()}"
            return hashlib.md5(machine_info.encode()).hexdigest()[:16]
        except:
            return "unknown_machine"
    
    def _generate_signature(self, license_type: str) -> str:
        """生成许可证签名"""
        key = "TOOLBOX_2024_TRIAL"
        signature_data = f"{license_type}-{datetime.now().strftime('%Y%m%d')}-{key}"
        return hashlib.sha256(signature_data.encode()).hexdigest()
    
    def _verify_signature(self, license_data: Dict) -> bool:
        """验证许可证签名"""
        try:
            expected_signature = self._generate_signature(license_data.get("type"))
            return license_data.get("signature") == expected_signature
        except:
            return False
    
    def _load_license(self) -> bool:
        """加载许可证文件"""
        if not os.path.exists(self.license_file):
            return False
        
        try:
            with open(self.license_file, 'r', encoding='utf-8') as f:
                encrypted_data = f.read().strip()
            
            decrypted_data = self.crypto.decrypt(encrypted_data)
            self._license_data = json.loads(decrypted_data)
            return True
            
        except Exception as e:
            logger.error(f"✗ 加载许可证失败: {e}")
            return False
    
    def _parse_datetime(self, date_string: str) -> datetime:
        """解析ISO格式的日期字符串"""
        try:
            # Python 3.7+
            return datetime.fromisoformat(date_string)
        except AttributeError:
            # Python 3.6兼容
            if 'T' in date_string:
                date_part, time_part = date_string.split('T')
                year, month, day = map(int, date_part.split('-'))
                time_parts = time_part.split(':')
                hour, minute = int(time_parts[0]), int(time_parts[1])
                second = int(time_parts[2].split('.')[0]) if len(time_parts) > 2 else 0
                return datetime(year, month, day, hour, minute, second)
            else:
                date_part, time_part = date_string.split(' ')
                year, month, day = map(int, date_part.split('-'))
                hour, minute, second = map(int, time_part.split(':'))
                return datetime(year, month, day, hour, minute, second)
    
    def validate_license(self) -> Tuple[bool, str, Dict]:
        """
        验证许可证有效性
        
        Returns:
            (是否有效, 消息, 许可证信息)
        """
        try:
            # 加载许可证
            if not self._load_license():
                return False, "许可证文件不存在或损坏", {}
            
            # 验证签名
            if not self._verify_signature(self._license_data):
                return False, "许可证签名无效", {}
            
            # 检查过期时间
            expire_time = self._parse_datetime(self._license_data.get('expire_time', ''))
            
            if datetime.now() > expire_time:
                days_expired = (datetime.now() - expire_time).days
                return False, f"许可证已过期 {days_expired} 天", self._license_data
            
            # 计算剩余天数
            remaining_days = (expire_time - datetime.now()).days
            
            if remaining_days < 30:
                return True, f"许可证即将过期，剩余 {remaining_days} 天", self._license_data
            
            return True, f"许可证有效，剩余 {remaining_days} 天", self._license_data
            
        except Exception as e:
            logger.error(f"✗ 验证许可证时出错: {e}")
            return False, f"验证许可证时出错: {str(e)}", {}
    
    def get_license_info(self) -> Dict:
        """获取许可证信息"""
        is_valid, message, data = self.validate_license()
        
        info = {
            'is_valid': is_valid,
            'message': message,
            'product': data.get('product', 'ToolBox'),
            'type': data.get('type', 'UNKNOWN'),
            'version': data.get('version', 'Unknown'),
            'create_time': data.get('create_time'),
            'expire_time': data.get('expire_time')
        }
        
        # 计算剩余天数
        if data.get('expire_time'):
            try:
                expire_time = self._parse_datetime(data['expire_time'])
                remaining_days = (expire_time - datetime.now()).days
                info['remaining_days'] = remaining_days
            except:
                pass
        
        return info
    
    def reset_trial_license(self) -> bool:
        """重置试用许可证"""
        try:
            if os.path.exists(self.license_file):
                os.remove(self.license_file)
            
            self._license_data = None
            self._create_trial_license()
            logger.info("✓ ToolBox试用许可证已重置")
            return True
            
        except Exception as e:
            logger.error(f"✗ 重置许可证失败: {e}")
            return False


# 全局许可证管理器实例
_license_manager = None

def get_license_manager() -> ToolBoxLicenseManager:
    """获取全局许可证管理器实例"""
    global _license_manager
    if _license_manager is None:
        _license_manager = ToolBoxLicenseManager()
    return _license_manager


def check_toolbox_license() -> bool:
    """检查ToolBox许可证"""
    manager = get_license_manager()
    is_valid, message, _ = manager.validate_license()
    
    if not is_valid:
        logger.warning(f"⚠️ 许可证问题: {message}")
    
    return is_valid
