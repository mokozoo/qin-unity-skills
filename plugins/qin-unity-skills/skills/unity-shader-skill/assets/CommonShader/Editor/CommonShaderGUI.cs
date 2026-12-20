using UnityEditor;
using UnityEngine;

namespace Qin.Lighting2D
{
    public sealed class CommonShaderGUI : ShaderGUI
    {
        public override void ValidateMaterial(Material material)
        {
            if (material.HasProperty("_AssignedMaps")) CommonShader2D.RefreshMaps(material);
        }

        public override void OnGUI(MaterialEditor editor, MaterialProperty[] properties)
        {
            MaterialProperty Draw(string name)
            {
                MaterialProperty _property = FindProperty(name, properties);
                editor.ShaderProperty(_property, _property.displayName);
                return _property;
            }

            bool Enabled(string name)
            {
                MaterialProperty _toggle = Draw(name);
                return _toggle.hasMixedValue || _toggle.floatValue > 0.5f;
            }

            Draw("_MainTex");
            Draw("_Color");
            Draw("_ReceiveLights");
            if (Enabled("_UseNormalMap"))
            {
                Draw("_NormalMap");
                Draw("_NormalStrength");
            }
            if (Enabled("_UseMaskMap")) Draw("_MaskTex");
            if (Enabled("_UseHDR"))
            {
                Draw("_EmissionMap");
                Draw("_EmissionColor");
                Draw("_EmissionStrength");
                Draw("_EmissionThreshold");
            }
            foreach (Object _target in editor.targets) ValidateMaterial((Material)_target);
        }
    }
}
