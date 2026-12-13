# Sign-in requests and sign-outs

A guard signs in on a site's device to start their shift. Two device commands help keep that honest:

- A **sign-in request** makes a device with nobody signed in sound an alarm and show Sign In Requested until somebody acknowledges it and signs in.
- A **sign-out** signs a named user out of a device, for example when they left without signing out.

Both need `device:command`, as well as `device:read` and `device:locate` to find the device. Both act on a real device in somebody's hands, so get the user's go-ahead for each one.

## 1. Find the device and who is signed in

Follow [devices.md](devices.md) to find the devices at the site. If any device there has somebody signed in, the site is covered: report who, and send nothing.

## 2. Request a sign-in

Send it to the nearest device, or to the one the user names:

```sh
python3 scripts/gql.py 'mutation ($id: UUID!) { infrastructure { device { command(deviceId: $id, command: { requestSignIn: true }) { id kind expiresAt } } } }' '{"id": "DEVICE_ID"}'
```

- A device that already has somebody signed in ignores the request, so it never interrupts a shift.
- Success means the push service accepted the request. Nothing confirms that the device rang. A device that is off or out of signal gets it only if it comes back before `expiresAt`, five minutes later.
- Send one request per device. Sending more does not make it louder.
- To see whether it worked, read the device's `user` again after a few minutes.

## 3. Sign a user out

Only when the user tells you the shift is over. Pass the `userId` from the device's `user`, not its `id`.

```sh
python3 scripts/gql.py 'mutation ($device: UUID!, $user: UUID!) { infrastructure { device { command(deviceId: $device, command: { signOut: { userId: $user } }) { id kind expiresAt } } } }' '{"device": "DEVICE_ID", "user": "USER_ID"}'
```

- The device returns to its sign-in screen at once, without asking the guard.
- It ignores the command unless that user is the one signed in on it, so it cannot sign out somebody who has just taken over.
- `signedInAt` tells you which shift a person signed in for. Somebody who signed in around the time the shift ended is probably the next shift: check with the user before you sign them out.
- Read the device's `user` again after a minute to confirm.

## Errors

- `DEVICE_UNREACHABLE`: the device cannot receive commands. It is revoked or has never registered for push messages. Report it and try another device at the site, if there is one.
- `SERVICE_UNAVAILABLE`: this Vigil server cannot send commands right now. Report it and stop.
- `FORBIDDEN`: the user lacks `device:command`. By default only the admin and owner roles have it.

## Doing this regularly

You run only when the user asks. To have coverage checked every hour, or shifts ended at a set time, the organization gives the job to one of its own agents inside Vigil, which runs on a schedule. Offer to write the instructions for that agent. See https://vigilsecure.co.za/documentation/examples/guard-check-ins/.
