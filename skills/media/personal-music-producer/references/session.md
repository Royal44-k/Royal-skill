# 录唱手记

《Don’t Hang Up》的原录有个地方唱得有点赶。男声刚说完第二次 *I’ll put the coffee on*，下一句 *I won’t hang up* 就进来了。明明是想多陪对方聊会儿，唱到这儿却连喘口气的空都快没了。

## 桥段怎么剪

打开 3:17 的原录，从 2:26 左右的女声开始听。到男声接话，他从哪个字开始赶？精剪版删了原录 2:32.55 到 2:34.45 这一段，共 1.90 秒，“煮咖啡”只唱一次。对听的时候，等两版的 *won’t* 都唱出来再停，听听哪一遍像是他真愿意留下来。

再往前到 1:14 至 1:22，乍听有点空，其实男声还在唱。他差点又说出 *I’m fine*，接着承认 *Then I stopped myself this time*。剪辑时两句都留了下来，后面用了原曲里的两个低鼓点接回副歌。

有人说“这里有点空”，先找回对方听的那一版。有分轨就单听干声，再把延迟效果加回来，看上句的回声有没有盖住这个字。两个人在对话，接话前那一拍也可以留着。听完觉得真该补一句，再给歌手写清谁来唱、从哪拍进。手上只有立体声混音，剪的时候就得连下面的和弦和鼓尾一起听。字幕能帮你找到那句话，具体剪在哪儿，听最后一个辅音。

## 同一个 Hook，换个人唱

最早那次男女声试听拿朗读录音调了音高，听着还是在念词。录这段时，我会请歌手试试这个唱法。“第一遍 *don’t* 稍微抢在鼓前面。你怕对方真挂了。到最后那句 *won’t*，你已经决定陪着了，这个字可以落稳一点。”两遍都贴近麦克风录一条干声，回听再挑要叠唱的地方。

比较两个歌手，就用同一条伴奏，从同一小节进。先分别听主唱和底鼓的音量合不合适，再把两版整体响度调到差不多。歌手降了八度，或者伴奏跟着移了调，都在试听备注里写明。用 Suno 生成两遍整曲，鼓和配器也可能变，所以那时选的是整版演绎。借参考歌找唱法，可以听咬字和音域。实际用到别人的录音或要仿用能被认出的嗓音，得先问清录音权利人和演唱者同意怎么用。

## 用 Suno 试唱《Save Me Some》

父亲想让女儿留一块蛋糕，带糖花的角上那块。到了末遍，是他把那块留给女儿。随包的旋律示范用琴声代唱。要听这几句唱出来的效果，可以在 Suno 的 Custom 里这样填。[主歌与标题旋律](songcraft.md)

**Title**

```text
Save Me Some
```

**Styles**

```text
American melodic rap, 136 BPM, half-time feel in D minor. Felt piano, short bass notes, a dry rim on three. Sing close to the mic, like the kid is still on the phone. Let “me” go by quick and lean up into “some.” An alto answers in the next bar. Keep the same tune for “Saved you some.” Sing it easy, like she already knows which piece is hers.
```

**Lyrics**

```text
[Chorus]
Save me some.
The corner with the rose.
Save me some.
You know the one.

[Final Chorus]
Saved you some.
The corner with the rose.
Saved you some.
Come on home.
```

*some* 落在哪一拍可以记在谱上。Lyrics 里只放要唱的词和段落名。生成后听见女低音接早了，就单修那句，写 `Let the lead finish “some.” Bring the alto in on the next bar.` 如果多出一层齐唱，Exclude 可以填 `stacked choir`。拿到音频，再听主唱与应答有没有唱反，核一下速度和调性。对方说“四句 Verse 和一段 Hook，我自己导入”，就只发这两段。[Custom 歌词](https://help.suno.com/en/articles/2415873) · [局部编辑](https://help.suno.com/en/articles/6141505)

## 给两版做个盲听

桥段前后各留一句，从同一句词开始截。《Don’t Hang Up》剪的是后半截，两版都可以从第 146 秒起。如果其中一版连前奏也剪短了，就要跟着改 `--start-b`。

```text
python scripts/audition_ab.py original.wav edit.wav coffee-XY.wav --start-a 146 --start-b 146 --seconds 14 --blind-key reveal.txt
```

在技能目录里运行这条命令。需要 Python 3.12+ 和带 loudnorm 的 FFmpeg，程序位置也可以用 `--ffmpeg "完整可执行文件路径"` 指定。给导出的 WAV 和存放答案的文本文件各取一个新名字。

脚本会匹配两段的播放响度，随机排成 X 和 Y，中间隔 0.75 秒。这例里，Y 从 14.75 秒开始。先选自己喜欢的那一遍，记下是哪个字让你选了它，再打开 `reveal.txt` 看版本。手里只有电平读数，就先记读数，等听过再写评价。[对听脚本](../scripts/audition_ab.py) · [FFmpeg 响度测量](https://ffmpeg.org/ffmpeg-filters.html#loudnorm)
