# ScriptableObject storage example

## Brief explanation

This example creates a client-writable account wallet for a game that has no wallet yet. Its `Coins` property uses DirectAccessOnline. When a game already owns its balance, follow that wallet's public API. For server-issued money, keep its validated grant command and show how the confirmed balance reaches the display. [Choose the owner for server data](../../unity-code-skill/references/so-data-controller.md#choose-the-owner-for-server-data)

## Concrete code

```csharp
// SOCurrencyData.cs
public sealed class SOCurrencyData : SODataController
{
    [SerializeField, FormerlySerializedAs("coins")] private int _coins;
    public override SODataMode? RequiredMode => SODataMode.DirectAccessOnline;
    public int Coins { get => Read(ref _coins); set => Write(ref _coins, value); }
}
```

After sign-in, the account owner opens the [wallet](../../unity-code-skill/assets/script/SODataController/Examples/SOCurrencyData.cs) once for the slot. A pickup calls `wallet.Coins += 3`. The getter can return 40 immediately, while the [online mode](../../unity-code-skill/assets/script/SODataController/Modes/SODirectAccessOnlineMode.cs) still has 37 confirmed. It queues the encrypted cache update and sends the new value asynchronously. A final acknowledgement updates the cache and raises `DataChanged`.

Keep purchases separate. Settle the exchange in one idempotent Unity Cloud Code request and display its authoritative result.

## Detailed explanation and steps

```text
Confirmed 37 → pick up 3 → visible 40
  ├─ 40 acknowledged → await a successful FlushAsync() → reopen the same slot → verify 40
  ├─ write rejected, baseline still 37, no newer edit → restore 37 → DataChanged("coins") and StorageFailed
  └─ another pickup makes 43 before the failure → preserve 43 as pending → StorageFailed
```

On restart the template loads the cached confirmed value when available, then reads the server. A pending record alone does not establish recovery. For a lost acknowledgement, check the same account and slot with a fresh read before interpreting the balance.
