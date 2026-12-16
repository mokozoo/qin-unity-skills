using UnityEngine;

namespace Qin.Spells
{
    // The backdrop is a separate, removable receiver. It never supplies the shape of an effect.
    public sealed class SpellStage : MonoBehaviour
    {
        SpellMesh stage;
        void Awake()
        {
            stage = new SpellMesh(transform, "Body", -10, 4, 2);
            stage.Pair(new Vector3(-7,0,5), Vector3.up*4, Color.white,-7,false,6);
            stage.Pair(new Vector3(7,0,5), Vector3.up*4, Color.white,7,true,6);
            stage.Draw(0,0,1);
        }

        void OnDestroy() => stage?.Dispose();
    }
}
