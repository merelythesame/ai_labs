while IFS= read -r prompt || [ -n "$prompt" ]; do
    echo "Промпт: $prompt"

    python stream_demo.py \
        --base-url http://localhost:8080/v1 \
        --model local \
        --prompt "$prompt" \
        --temperature 0 \
        --seed 42 \
        --max-tokens 512

    echo "--------------------------------"
done < prompts.txt | tee quality_before.txt