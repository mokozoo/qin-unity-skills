using System;
using System.Threading.Tasks;
using UnityEngine;

// Optional. Attach to the game's existing persistent data host and assign each owned SO once.
[DisallowMultipleComponent]
public sealed class SODataLifecycle : MonoBehaviour
{
    [Flags]
    public enum Checkpoint { None = 0, Pause = 1, LostFocus = 2, Quit = 4 }

    [Flags]
    public enum Refresh { None = 0, Resume = 1, GainedFocus = 2 }

    [Serializable]
    private sealed class Binding
    {
        public SODataController data;
        public Checkpoint saveOn = Checkpoint.Pause | Checkpoint.LostFocus | Checkpoint.Quit;
        public Refresh refreshOn = Refresh.Resume | Refresh.GainedFocus;
        [NonSerialized] public Task<bool> saving;
        [NonSerialized] public SOStorageMode savedBinding;
        [NonSerialized] public SOStorageMode returningBinding;
    }

    [SerializeField] private Binding[] _domains = Array.Empty<Binding>();
    private bool _paused;
    private bool _focused = true;
    private bool _quitting;
    private int _transition;
    private Refresh _pendingRefresh;

    // Use to copy transient state into the already bound SO before the checkpoint.
    public event Action<Checkpoint> BeforeCheckpoint;
    public event Action<Refresh> Foregrounded;

    private void OnEnable()
    {
        _focused = Application.isFocused;
        _paused = _quitting = false;
        _pendingRefresh = Refresh.None;
        try
        {
            foreach (Binding entry in _domains)
            {
                if (entry?.data == null) throw new InvalidOperationException("Assign each lifecycle domain.");
                if (entry.data.ApplicationOwner != null) throw new InvalidOperationException("Duplicate lifecycle owner for " + entry.data.name);
                entry.data.ApplicationOwner = this;
            }
        }
        catch
        {
            ReleaseBindings();
            enabled = false;
            throw;
        }
    }

    private void OnDisable() => ReleaseBindings();

    private void ReleaseBindings()
    {
        ++_transition;
        foreach (Binding entry in _domains)
        {
            if (entry?.data == null || !ReferenceEquals(entry.data.ApplicationOwner, this)) continue;
            entry.data.ApplicationOwner = null;
            entry.returningBinding = entry.savedBinding = null;
            entry.saving = null;
        }
    }

    private void OnApplicationPause(bool paused)
    {
        if (!isActiveAndEnabled || _quitting || paused == _paused) return;
        _paused = paused;
        if (paused) Save(Checkpoint.Pause);
        else Return(Refresh.Resume);
    }

    private void OnApplicationFocus(bool focused)
    {
        if (!isActiveAndEnabled || _quitting || focused == _focused) return;
        _focused = focused;
        if (!focused) Save(Checkpoint.LostFocus);
        else Return(Refresh.GainedFocus);
    }

    private void OnApplicationQuit()
    {
        if (!isActiveAndEnabled || _quitting) return;
        _quitting = true;
        Save(Checkpoint.Quit);
    }

    private void Save(Checkpoint reason)
    {
        ++_transition;
        _pendingRefresh = Refresh.None;
        try { BeforeCheckpoint?.Invoke(reason); }
        catch (Exception error) { Debug.LogException(error); }
        foreach (Binding entry in _domains)
        {
            entry.returningBinding = null;
            SODataController data = entry.data;
            if (data == null || !ReferenceEquals(data.ApplicationOwner, this)) continue;
            SOStorageMode slot = data.ApplicationBinding;
            entry.returningBinding = slot;
            if ((entry.saveOn & reason) == 0 || slot == null || data.Mode == SODataMode.None || data.StorageError is SODataConflictException) continue;
            // The storage mode owns coalescing and retry. A later pause may contain edits made after focus loss.
            entry.savedBinding = slot;
            entry.saving = CheckpointAsync(data, slot);
        }
    }

    private void Return(Refresh reason)
    {
        _pendingRefresh |= reason;
        if (_paused || !_focused) return;
        Refresh triggers = _pendingRefresh;
        _pendingRefresh = Refresh.None;
        int transition = ++_transition;
        foreach (Binding entry in _domains)
        {
            SOStorageMode slot = entry.returningBinding;
            entry.returningBinding = null;
            if ((entry.refreshOn & triggers) == 0) continue;
            if (slot is SOLocalFileOnlineMode || (slot is SODirectAccessOnlineMode && !(slot is SORealtimeOnlineMode)))
                RefreshBoundDomain(entry, slot, transition);
        }
        try { Foregrounded?.Invoke(triggers); }
        catch (Exception error) { Debug.LogException(error); }
    }

    private static async Task<bool> CheckpointAsync(SODataController data, SOStorageMode slot)
    {
        try
        {
            await data.FlushAsync();
            return true;
        }
        catch (Exception error)
        {
            Report(data, slot, error);
            return false;
        }
    }

    // A resume and a focus gain may arrive in either order. Never refresh a replacement player.
    private async void RefreshBoundDomain(Binding entry, SOStorageMode slot, int transition)
    {
        SODataController data = entry.data;
        if (data == null || data.ApplicationBinding != slot || !ReferenceEquals(data.ApplicationOwner, this)) return;
        try
        {
            if (entry.savedBinding == slot && entry.saving != null && !await entry.saving) return;
            if (data == null || data.ApplicationBinding != slot || transition != _transition) return;
            await data.Initialization;
            if (this == null || data == null || transition != _transition || !ReferenceEquals(data.ApplicationOwner, this) ||
                data.ApplicationBinding != slot || !data.IsReady || data.StorageError is SODataConflictException) return;
            await data.RefreshAsync();
        }
        catch (Exception error) { Report(data, slot, error); }
    }

    private static void Report(SODataController data, SOStorageMode slot, Exception error)
    {
        if (data != null && data.ApplicationBinding == slot && !ReferenceEquals(data.StorageError, error)) data.Failed(error);
    }
}
